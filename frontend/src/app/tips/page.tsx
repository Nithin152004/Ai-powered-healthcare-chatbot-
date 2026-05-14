"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function TipsPage() {
  const [tips, setTips] = useState<string[]>([]);

  useEffect(() => {
    void api
      .get("/health-tips")
      .then((r) => setTips(r.data.tips || []))
      .catch(() =>
        setTips([
          "Prioritize sleep, hydration, and movement.",
          "Seek clinicians for new, worsening, or severe symptoms.",
        ])
      );
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900 dark:text-white">Daily health tips</h1>
      <div className="grid gap-4 md:grid-cols-2">
        {tips.map((tip, i) => (
          <GlassCard key={i} className="p-4 text-sm text-slate-700 dark:text-slate-200" delay={i * 0.05}>
            {tip}
          </GlassCard>
        ))}
      </div>
      <Disclaimer />
    </div>
  );
}
