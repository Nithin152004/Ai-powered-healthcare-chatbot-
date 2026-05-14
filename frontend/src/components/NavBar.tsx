"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useTheme } from "next-themes";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";

const links = [
  { href: "/chat", label: "Assistant" },
  { href: "/history", label: "History" },
  { href: "/tips", label: "Health tips" },
  { href: "/emergency", label: "Emergency" },
  { href: "/profile", label: "Profile" },
  { href: "/admin", label: "Admin" },
];

export function NavBar() {
  const pathname = usePathname();
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);

  return (
    <motion.header
      initial={{ y: -16, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className="sticky top-0 z-40 border-b border-white/10 bg-slate-950/60 backdrop-blur-xl"
    >
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
        <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight text-teal-300">
          <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-teal-400 to-cyan-600 text-slate-950 shadow-lg shadow-teal-500/30">
            M
          </span>
          <span>MediAI Nexus</span>
        </Link>
        <nav className="hidden flex-wrap items-center gap-1 md:flex">
          {links.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className={`rounded-full px-3 py-1.5 text-sm transition ${
                pathname === l.href
                  ? "bg-teal-500/20 text-teal-200"
                  : "text-slate-300 hover:bg-white/5"
              }`}
            >
              {l.label}
            </Link>
          ))}
        </nav>
        <div className="flex items-center gap-2">
          {mounted && (
            <button
              type="button"
              onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
              className="rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs text-slate-200 hover:bg-white/10"
            >
              {theme === "dark" ? "Light" : "Dark"}
            </button>
          )}
          <Link
            href="/login"
            className="rounded-full bg-gradient-to-r from-teal-400 to-cyan-500 px-4 py-1.5 text-xs font-semibold text-slate-950 shadow-lg shadow-teal-500/25"
          >
            Account
          </Link>
        </div>
      </div>
    </motion.header>
  );
}
