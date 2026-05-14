"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { api, loadStoredToken, setAuthToken } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";
import type { Lang } from "@/lib/i18n";
import { t } from "@/lib/i18n";

type Msg = { id: string; role: "user" | "assistant"; content: string };

type Session = { id: string; title: string; messages: Msg[] };

export default function ChatPage() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState("");
  const [busy, setBusy] = useState(false);
  const [lang, setLang] = useState<Lang>("en");
  const [useStream, setUseStream] = useState(false);
  const [healthScore, setHealthScore] = useState<number | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    loadStoredToken();
    void refreshHistory();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streaming]);

  async function refreshHistory(): Promise<Session[]> {
    try {
      const { data } = await api.get("/history");
      const list: Session[] = data.sessions || [];
      setSessions(list);
      return list;
    } catch {
      setSessions([]);
      return [];
    }
  }

  function selectSession(id: string) {
    setActiveId(id);
    const s = sessions.find((x) => x.id === id);
    setMessages(s?.messages || []);
    setStreaming("");
  }

  async function send(e: FormEvent) {
    e.preventDefault();
    if (!input.trim() || busy) return;
    const token = typeof window !== "undefined" ? localStorage.getItem("mediai_token") : null;
    if (!token) return;
    setBusy(true);
    const userMsg: Msg = { id: crypto.randomUUID(), role: "user", content: input.trim() };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setStreaming("");

    const base = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

    if (useStream) {
      try {
        const res = await fetch(`${base}/chat`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            message: userMsg.content,
            session_id: activeId,
            stream: true,
            language: lang,
          }),
        });
        if (!res.ok || !res.body) throw new Error("stream failed");
        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        let sid = activeId;
        let acc = "";
        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          const parts = buffer.split("\n\n");
          buffer = parts.pop() || "";
          for (const block of parts) {
            const line = block.trim();
            if (!line.startsWith("data:")) continue;
            const payload = JSON.parse(line.slice(5).trim());
            if (payload.type === "session") {
              sid = payload.session_id;
              setActiveId(sid);
            } else if (payload.type === "token") {
              acc += payload.content;
              setStreaming(acc);
            }
          }
        }
        setMessages((m) => [...m, { id: crypto.randomUUID(), role: "assistant", content: acc }]);
        setStreaming("");
        const list = await refreshHistory();
        if (sid) {
          const sess = list.find((x) => x.id === sid);
          if (sess?.messages?.length) setMessages(sess.messages);
        }
      } catch {
        setMessages((m) => [
          ...m,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: "Streaming unavailable — toggle off streaming or configure OPENAI_API_KEY on the API.",
          },
        ]);
      } finally {
        setBusy(false);
      }
      return;
    }

    try {
      const { data } = await api.post("/chat", {
        message: userMsg.content,
        session_id: activeId,
        stream: false,
        language: lang,
      });
      const list = await refreshHistory();
      const s = list.find((x) => x.id === data.session_id);
      setActiveId(data.session_id);
      if (s?.messages?.length) {
        setMessages(s.messages);
      } else {
        setMessages((m) => [...m, { id: crypto.randomUUID(), role: "assistant", content: data.reply }]);
      }
      setHealthScore(typeof data.health_score === "number" ? data.health_score : null);
    } catch {
      setMessages((m) => [
        ...m,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: "Please sign in again — your session may have expired.",
        },
      ]);
    } finally {
      setBusy(false);
    }
  }

  function startVoice() {
    const Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Rec) {
      alert("Voice input is not supported in this browser.");
      return;
    }
    const r = new Rec();
    r.lang = lang === "es" ? "es-ES" : lang === "hi" ? "hi-IN" : "en-US";
    r.onresult = (ev: SpeechRecognitionEvent) => {
      const text = ev.results[0][0].transcript;
      setInput((prev) => (prev ? `${prev} ${text}` : text));
    };
    r.start();
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[260px,1fr]">
      <GlassCard className="p-4 h-fit lg:sticky lg:top-24">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-teal-100">Conversations</h2>
          <button
            type="button"
            className="text-xs text-teal-600 hover:underline dark:text-teal-300"
            onClick={() => {
              setActiveId(null);
              setMessages([]);
            }}
          >
            New
          </button>
        </div>
        <div className="mt-3 max-h-[420px] space-y-2 overflow-y-auto text-sm">
          {sessions.map((s) => (
            <button
              key={s.id}
              type="button"
              onClick={() => selectSession(s.id)}
              className={`w-full rounded-xl px-3 py-2 text-left transition ${
                activeId === s.id ? "bg-teal-500/20 text-teal-100" : "hover:bg-white/5 text-slate-600 dark:text-slate-300"
              }`}
            >
              {s.title}
            </button>
          ))}
          {!sessions.length && <p className="text-xs text-slate-500">No history yet.</p>}
        </div>
        <Link href="/login" className="mt-4 block text-center text-xs text-teal-600 dark:text-teal-300">
          Re-authenticate
        </Link>
      </GlassCard>

      <div className="space-y-4">
        <GlassCard className="flex min-h-[480px] flex-col p-4">
          <div className="mb-3 flex flex-wrap items-center gap-3 text-xs text-slate-600 dark:text-slate-300">
            <label className="flex items-center gap-1">
              <span>Language</span>
              <select
                value={lang}
                onChange={(e) => setLang(e.target.value as Lang)}
                className="rounded-lg border border-white/10 bg-slate-950/40 px-2 py-1"
              >
                <option value="en">English</option>
                <option value="es">Español</option>
                <option value="hi">हिन्दी</option>
              </select>
            </label>
            <label className="flex items-center gap-1">
              <input type="checkbox" checked={useStream} onChange={(e) => setUseStream(e.target.checked)} />
              Stream (needs OpenAI key)
            </label>
            {healthScore !== null && (
              <span className="rounded-full border border-teal-500/30 bg-teal-500/10 px-3 py-1 text-teal-200">
                AI health score (info only): {healthScore}
              </span>
            )}
            <button
              type="button"
              onClick={() => setAuthToken(null)}
              className="ml-auto rounded-full border border-white/10 px-3 py-1 hover:bg-white/5"
            >
              Log out
            </button>
          </div>
          <div className="flex-1 space-y-3 overflow-y-auto pr-1">
            <AnimatePresence initial={false}>
              {messages.map((m) => (
                <motion.div
                  key={m.id}
                  layout
                  initial={{ opacity: 0, y: 6 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`max-w-[90%] rounded-2xl px-4 py-2 text-sm leading-relaxed ${
                    m.role === "user"
                      ? "ml-auto bg-gradient-to-br from-teal-500/30 to-cyan-500/20 text-slate-900 dark:text-slate-50"
                      : "mr-auto border border-white/10 bg-slate-950/40 text-slate-100"
                  }`}
                >
                  {m.content}
                </motion.div>
              ))}
            </AnimatePresence>
            {streaming && (
              <div className="mr-auto max-w-[90%] rounded-2xl border border-teal-400/30 bg-teal-500/10 px-4 py-2 text-sm text-teal-50">
                {streaming}
                <span className="ml-1 inline-block h-3 w-1 animate-pulse bg-teal-300" />
              </div>
            )}
            <div ref={bottomRef} />
          </div>
          <form onSubmit={send} className="mt-4 flex gap-2">
            <button
              type="button"
              onClick={startVoice}
              className="rounded-xl border border-white/10 bg-white/5 px-3 text-lg"
              title="Voice input"
            >
              🎙
            </button>
            <input
              className="flex-1 rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 outline-none ring-teal-400/30 focus:ring dark:border-white/10 dark:bg-slate-950/60 dark:text-slate-100"
              placeholder={t(lang, "chatPlaceholder")}
              value={input}
              onChange={(e) => setInput(e.target.value)}
            />
            <button
              disabled={busy}
              type="submit"
              className="rounded-xl bg-gradient-to-r from-teal-400 to-cyan-500 px-4 py-2 text-sm font-semibold text-slate-950 disabled:opacity-50"
            >
              Send
            </button>
          </form>
        </GlassCard>
        <Disclaimer lang={lang} />
      </div>
    </div>
  );
}
