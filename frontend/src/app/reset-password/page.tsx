"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function ResetPasswordPage() {
  const [token, setToken] = useState("");
  const [password, setPassword] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    const { data } = await api.post("/reset-password", { token, new_password: password });
    setMsg(data.message);
  }

  return (
    <div className="mx-auto max-w-md space-y-6">
      <GlassCard className="p-8">
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">Reset password</h1>
        <form onSubmit={onSubmit} className="mt-6 space-y-4">
          <input
            className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-white/10 dark:bg-slate-950/60"
            placeholder="Reset token"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            required
          />
          <input
            className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-white/10 dark:bg-slate-950/60"
            placeholder="New password"
            type="password"
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <button className="w-full rounded-xl bg-teal-500 py-2 text-sm font-semibold text-slate-950" type="submit">
            Update password
          </button>
        </form>
        {msg && (
          <p className="mt-3 text-sm text-teal-600 dark:text-teal-300">
            {msg} —{" "}
            <Link href="/login" className="underline">
              Sign in
            </Link>
          </p>
        )}
      </GlassCard>
      <Disclaimer />
    </div>
  );
}
