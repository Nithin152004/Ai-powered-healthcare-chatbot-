"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api, setAuthToken } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const { data } = await api.post("/login", { email, password });
      setAuthToken(data.access_token);
      router.push("/chat");
    } catch {
      setError("Invalid credentials");
    }
  }

  return (
    <div className="mx-auto max-w-md space-y-6">
      <GlassCard className="p-8">
        <h1 className="text-2xl font-semibold text-slate-900 dark:text-white">Welcome back</h1>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">Sign in to continue your care journey.</p>
        <form onSubmit={onSubmit} className="mt-6 space-y-4">
          <div>
            <label className="text-xs text-slate-500 dark:text-slate-400">Email</label>
            <input
              className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 outline-none ring-teal-400/40 focus:ring dark:border-white/10 dark:bg-slate-950/60 dark:text-slate-100"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="text-xs text-slate-500 dark:text-slate-400">Password</label>
            <input
              className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 outline-none ring-teal-400/40 focus:ring dark:border-white/10 dark:bg-slate-950/60 dark:text-slate-100"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          {error && <p className="text-sm text-rose-400">{error}</p>}
          <button
            type="submit"
            className="w-full rounded-xl bg-gradient-to-r from-teal-400 to-cyan-500 py-2.5 text-sm font-semibold text-slate-950"
          >
            Sign in
          </button>
        </form>
        <div className="mt-4 flex justify-between text-xs text-slate-500 dark:text-slate-400">
          <Link href="/register" className="hover:text-teal-300">
            Create account
          </Link>
          <Link href="/forgot-password" className="hover:text-teal-300">
            Forgot password
          </Link>
        </div>
      </GlassCard>
      <Disclaimer />
    </div>
  );
}
