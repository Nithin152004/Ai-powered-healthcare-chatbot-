"use client";

import { useEffect, useState } from "react";
import { api, loadStoredToken } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function AdminPage() {
  const [stats, setStats] = useState<Record<string, unknown> | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    loadStoredToken();
    void api
      .get("/admin/stats")
      .then((r) => {
        setStats(r.data);
        setErr(null);
      })
      .catch(() => setErr("Admin access required or not authenticated."));
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900 dark:text-white">Admin analytics</h1>
      {err && <p className="text-sm text-rose-400">{err}</p>}
      {stats && (
        <div className="grid gap-4 md:grid-cols-3">
          {["total_users", "total_chats", "total_predictions", "total_emergency_alerts", "predictions_last_7_days"].map(
            (k) => (
              <GlassCard key={k} className="p-4">
                <p className="text-xs uppercase tracking-wide text-slate-500">{k.replace(/_/g, " ")}</p>
                <p className="mt-2 text-3xl font-semibold text-teal-300">{String(stats[k] ?? "—")}</p>
              </GlassCard>
            )
          )}
        </div>
      )}
      {stats && Array.isArray(stats.top_predicted_conditions) && (
        <GlassCard className="p-4">
          <h2 className="text-sm font-semibold text-teal-200">Top conditions (7 days)</h2>
          <ul className="mt-3 space-y-2 text-sm text-slate-200">
            {(stats.top_predicted_conditions as { disease: string; count: number }[]).map((x) => (
              <li key={x.disease} className="flex justify-between border-b border-white/5 py-1">
                <span>{x.disease}</span>
                <span className="text-teal-300">{x.count}</span>
              </li>
            ))}
          </ul>
        </GlassCard>
      )}
      <Disclaimer />
    </div>
  );
}
