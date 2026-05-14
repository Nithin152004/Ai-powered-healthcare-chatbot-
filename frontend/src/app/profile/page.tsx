"use client";

import { FormEvent, useEffect, useState } from "react";
import { api, loadStoredToken } from "@/lib/api";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function ProfilePage() {
  const [fullName, setFullName] = useState("");
  const [lang, setLang] = useState("en");
  const [email, setEmail] = useState("");

  useEffect(() => {
    loadStoredToken();
    void api
      .get("/profile")
      .then((r) => {
        setFullName(r.data.full_name);
        setLang(r.data.preferred_language);
        setEmail(r.data.email);
      })
      .catch(() => {});
  }, []);

  async function save(e: FormEvent) {
    e.preventDefault();
    await api.patch("/profile", { full_name: fullName, preferred_language: lang });
  }

  async function downloadPdf() {
    const token = localStorage.getItem("mediai_token");
    const base = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
    const res = await fetch(`${base}/report/pdf`, { headers: { Authorization: `Bearer ${token}` } });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "mediai-summary.pdf";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="mx-auto max-w-lg space-y-6">
      <GlassCard className="p-8">
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">Profile &amp; privacy</h1>
        <p className="mt-2 text-xs text-slate-500">Email: {email || "—"}</p>
        <form onSubmit={save} className="mt-6 space-y-4">
          <div>
            <label className="text-xs text-slate-500">Display name</label>
            <input
              className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-white/10 dark:bg-slate-950/60"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
            />
          </div>
          <div>
            <label className="text-xs text-slate-500">Preferred language code</label>
            <input
              className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-white/10 dark:bg-slate-950/60"
              value={lang}
              onChange={(e) => setLang(e.target.value)}
            />
          </div>
          <button type="submit" className="w-full rounded-xl bg-teal-500 py-2 text-sm font-semibold text-slate-950">
            Save
          </button>
        </form>
        <button
          type="button"
          onClick={() => void downloadPdf()}
          className="mt-4 w-full rounded-xl border border-white/15 py-2 text-sm text-teal-200 hover:bg-white/5"
        >
          Download PDF summary (non-clinical)
        </button>
      </GlassCard>
      <Disclaimer />
    </div>
  );
}
