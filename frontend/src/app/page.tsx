"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { GlassCard } from "@/components/GlassCard";
import { Disclaimer } from "@/components/Disclaimer";

export default function Home() {
  return (
    <div className="space-y-12">
      <section className="grid gap-10 md:grid-cols-[1.1fr,0.9fr] md:items-center">
        <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.6 }}>
          <p className="text-sm font-medium uppercase tracking-[0.25em] text-teal-400/90">MediAI Nexus</p>
          <h1 className="mt-3 text-balance text-4xl font-semibold tracking-tight text-slate-900 dark:text-white md:text-5xl">
            Intelligent healthcare assistant for safer first conversations.
          </h1>
          <p className="mt-4 max-w-xl text-lg text-slate-600 dark:text-slate-300">
            Understand symptoms, surface possibilities, detect emergencies, and organize guidance — with privacy-aware
            storage and clinician-first disclaimers.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              href="/chat"
              className="rounded-full bg-gradient-to-r from-teal-400 to-cyan-500 px-6 py-3 text-sm font-semibold text-slate-950 shadow-xl shadow-teal-500/30"
            >
              Open assistant
            </Link>
            <Link
              href="/register"
              className="rounded-full border border-white/20 bg-white/10 px-6 py-3 text-sm font-medium text-slate-100 backdrop-blur"
            >
              Create account
            </Link>
          </div>
        </motion.div>
        <GlassCard className="p-8">
            <h2 className="text-lg font-semibold text-teal-800 dark:text-teal-200">Designed for safety</h2>
          <ul className="mt-4 space-y-3 text-sm text-slate-700 dark:text-slate-200/90">
            <li>• Symptom follow-ups and severity hints</li>
            <li>• Ensemble ML triage (Random Forest, XGBoost, Logistic Regression)</li>
            <li>• Emergency phrase detection with clear escalation paths</li>
            <li>• JWT auth, encrypted chat storage, admin analytics</li>
            <li>• Voice input, PDF summaries, multilingual UI strings</li>
          </ul>
        </GlassCard>
      </section>
      <Disclaimer />
    </div>
  );
}
