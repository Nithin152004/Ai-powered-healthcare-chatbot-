"use client";

import { useEffect, useState } from "react";
import { api, loadStoredToken } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function HistoryPage() {
  const [sessions, setSessions] = useState<{ id: string; title: string; messages: { role: string; content: string }[] }[]>(
    []
  );
  const [predictions, setPredictions] = useState<{ id: string; created_at: string; results: { consensus_top?: { disease: string; confidence: number }[] } }[]>(
    []
  );

  useEffect(() => {
    loadStoredToken();
    void api
      .get("/history")
      .then((r) => setSessions(r.data.sessions || []))
      .catch(() => setSessions([]));
    void api
      .get("/predictions/history")
      .then((r) => setPredictions(r.data || []))
      .catch(() => setPredictions([]));
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900 dark:text-white">Chat &amp; prediction history</h1>
      <h2 className="text-lg font-medium text-teal-700 dark:text-teal-200">Chats</h2>
      <div className="grid gap-4 md:grid-cols-2">
        {sessions.map((s) => (
          <GlassCard key={s.id} className="p-4">
            <h2 className="text-sm font-semibold text-teal-200">{s.title}</h2>
            <div className="mt-2 max-h-56 space-y-2 overflow-y-auto text-xs text-slate-200/90">
              {s.messages.map((m, i) => (
                <p key={i}>
                  <span className="font-medium text-teal-400">{m.role}:</span> {m.content}
                </p>
              ))}
            </div>
          </GlassCard>
        ))}
        {!sessions.length && <p className="text-sm text-slate-500">No sessions yet — start in the assistant.</p>}
      </div>
      <h2 className="text-lg font-medium text-teal-700 dark:text-teal-200">Model runs</h2>
      <div className="grid gap-4 md:grid-cols-2">
        {predictions.map((p) => (
          <GlassCard key={p.id} className="p-4 text-xs text-slate-600 dark:text-slate-300">
            <p className="font-mono text-[10px] text-slate-500">{p.created_at}</p>
            <ul className="mt-2 space-y-1">
              {(p.results?.consensus_top || []).slice(0, 3).map((x) => (
                <li key={x.disease}>
                  {x.disease} — {(x.confidence * 100).toFixed(1)}%
                </li>
              ))}
            </ul>
          </GlassCard>
        ))}
        {!predictions.length && <p className="text-sm text-slate-500">No predictions stored yet.</p>}
      </div>
      <Disclaimer />
    </div>
  );
}
