"use client";

import { FormEvent, useState } from "react";
import { api } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";
import { t, type Lang } from "@/lib/i18n";

export default function EmergencyPage() {
  const [text, setText] = useState("");
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [lang, setLang] = useState<Lang>("en");

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    const { data } = await api.post("/emergency-check", { text });
    setResult(data);
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <GlassCard className="p-6">
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">{t(lang, "emergencyTitle")}</h1>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          Describe symptoms in free text. If emergency patterns are detected, you will see an urgent notice. This is
          not a substitute for calling emergency services when you feel unsafe.
        </p>
        <div className="mt-4 flex gap-2">
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value as Lang)}
            className="rounded-lg border border-white/10 bg-slate-950/50 px-2 py-1 text-xs"
          >
            <option value="en">English</option>
            <option value="es">Español</option>
            <option value="hi">हिन्दी</option>
          </select>
        </div>
        <form onSubmit={onSubmit} className="mt-4 space-y-3">
          <textarea
            className="min-h-[120px] w-full rounded-xl border border-slate-200 bg-white p-3 text-sm dark:border-white/10 dark:bg-slate-950/60"
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="e.g. crushing chest pain and shortness of breath…"
          />
          <button className="rounded-xl bg-rose-500 px-4 py-2 text-sm font-semibold text-white" type="submit">
            Analyze for emergency cues
          </button>
        </form>
        {result?.is_emergency ? (
          <div className="mt-4 rounded-xl border border-rose-500/40 bg-rose-950/40 p-4 text-sm text-rose-50">
            <p className="font-semibold">Possible emergency</p>
            <p className="mt-2">{(result.user_message as string) || "Seek immediate in-person care."}</p>
          </div>
        ) : (
          result && (
            <p className="mt-4 text-sm text-teal-200">
              No obvious emergency phrases detected — still contact a clinician if you feel unwell.
            </p>
          )
        )}
      </GlassCard>
      <Disclaimer lang={lang} />
    </div>
  );
}
