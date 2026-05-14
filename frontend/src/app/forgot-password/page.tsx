"use client";

import { FormEvent, useState } from "react";
import { api } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  const [token, setToken] = useState<string | null>(null);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    const { data } = await api.post("/forgot-password", { email });
    setMsg(data.message);
    setToken(data.dev_reset_token || null);
  }

  return (
    <div className="mx-auto max-w-md space-y-6">
      <GlassCard className="p-8">
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">Forgot password</h1>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          For production, this would trigger email. In development the API may return a reset token for testing.
        </p>
        <form onSubmit={onSubmit} className="mt-6 space-y-4">
          <input
            className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-white/10 dark:bg-slate-950/60"
            placeholder="Email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <button className="w-full rounded-xl bg-teal-500 py-2 text-sm font-semibold text-slate-950" type="submit">
            Request reset
          </button>
        </form>
        {msg && <p className="mt-3 text-sm text-slate-600 dark:text-slate-300">{msg}</p>}
        {token && (
          <p className="mt-2 break-all text-xs text-amber-300">
            Dev token (use on reset page): <code>{token}</code>
          </p>
        )}
      </GlassCard>
      <Disclaimer />
    </div>
  );
}
