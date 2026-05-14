"use client";

import { motion } from "framer-motion";
import { ReactNode } from "react";

export function GlassCard({
  children,
  className = "",
  delay = 0,
}: {
  children: ReactNode;
  className?: string;
  delay?: number;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, delay }}
      className={`rounded-2xl border border-white/15 bg-white/10 dark:bg-slate-900/40 backdrop-blur-xl shadow-[0_8px_40px_rgba(15,118,110,0.15)] ${className}`}
    >
      {children}
    </motion.div>
  );
}
