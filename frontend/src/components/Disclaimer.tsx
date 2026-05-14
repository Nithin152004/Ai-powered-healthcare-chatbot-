"use client";

import { t, type Lang } from "@/lib/i18n";

export function Disclaimer({ lang = "en" }: { lang?: Lang }) {
  return (
    <p className="text-xs text-slate-500 dark:text-slate-400 border border-white/10 rounded-xl px-4 py-3 bg-white/5">
      {t(lang, "disclaimer")}
    </p>
  );
}
