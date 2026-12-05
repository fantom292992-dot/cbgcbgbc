"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  Compass,
  Database,
  Download,
  FileSearch,
  Film,
  Layers,
  ShieldCheck,
  Target,
  Users,
} from "lucide-react";

const NAV_ITEMS = [
  { href: "/", label: "Executive Overview", icon: BarChart3 },
  { href: "/niches", label: "Niche Explorer", icon: Compass },
  { href: "/videos", label: "Viral Video Database", icon: Film },
  { href: "/channels", label: "Channel Intelligence", icon: Users },
  { href: "/analysis", label: "Deep Video Analysis", icon: FileSearch },
  { href: "/monetization", label: "Monetization Intel", icon: ShieldCheck },
  { href: "/production", label: "Production Feasibility", icon: Layers },
  { href: "/strategy", label: "Final Strategy & Plan", icon: Target },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const activeItem = NAV_ITEMS.find((n) => n.href === pathname) || NAV_ITEMS[0];

  return (
    <div className="min-h-screen flex bg-[#09090B] text-[#FAFAFA]">
      {/* Fixed Left Sidebar */}
      <aside className="w-60 shrink-0 border-r border-[#27272A] bg-[#111113] flex flex-col justify-between sticky top-0 h-screen">
        <div>
          <div className="px-4 py-4 border-b border-[#27272A]">
            <div className="flex items-center gap-2">
              <div className="w-6 h-6 rounded bg-[#18181B] border border-[#3B82F6]/50 text-[#FAFAFA] flex items-center justify-center text-xs font-mono font-bold">
                YT
              </div>
              <div>
                <div className="text-xs font-semibold tracking-tight text-[#FAFAFA]">
                  YT Market Intelligence
                </div>
                <div className="text-[11px] text-[#71717A] font-mono">
                  Anchor: 2026-12-05
                </div>
              </div>
            </div>
          </div>

          <nav className="p-2.5 space-y-0.5">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-2.5 px-2.5 py-2 text-[13px] font-medium rounded transition-colors ${
                    active
                      ? "bg-blue-500/10 text-blue-400 border border-blue-500/30"
                      : "text-[#A1A1AA] hover:bg-[#18181B] hover:text-[#FAFAFA] border border-transparent"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="p-3 border-t border-[#27272A] space-y-2 text-[11px] text-[#A1A1AA] bg-[#141417]">
          <div className="flex items-center gap-1.5 font-medium text-[#FAFAFA]">
            <Database className="w-3.5 h-3.5 text-blue-400" />
            <span>Local SQLite Persisted</span>
          </div>
          <div className="font-mono text-[10px] leading-relaxed text-[#71717A]">
            30d: 2026-11-05 → 12-05
            <br />
            90d: 2026-09-06 → 12-05
            <br />
            Anti-Bias: No Homepage Feed
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="h-13 border-b border-[#27272A] bg-[#111113]/95 backdrop-blur px-6 flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-4 min-w-0">
            <h1 className="text-sm font-semibold tracking-tight text-[#FAFAFA] truncate">
              {activeItem.label}
            </h1>
            <div className="hidden lg:flex items-center gap-2 text-[10px] text-[#A1A1AA] border-l border-[#27272A] pl-4">
              <span className="px-1.5 py-0.5 rounded border border-emerald-500/30 bg-emerald-500/10 text-emerald-400 font-medium">
                Observed
              </span>
              <span className="px-1.5 py-0.5 rounded border border-zinc-700 bg-zinc-800 text-zinc-300 font-medium">
                Calculated
              </span>
              <span className="px-1.5 py-0.5 rounded border border-blue-500/30 bg-blue-500/10 text-blue-400 font-medium">
                vidIQ
              </span>
              <span className="px-1.5 py-0.5 rounded border border-amber-500/30 bg-amber-500/10 text-amber-400 font-medium">
                Estimate
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <a
              href="/api/export/csv?table=videos"
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs font-medium border border-[#27272A] bg-[#18181B] hover:bg-[#27272A] text-[#FAFAFA] rounded transition-colors"
            >
              <Download className="w-3.5 h-3.5" />
              Export CSV
            </a>
            <a
              href="/api/export/json?table=all"
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs font-medium border border-blue-500 bg-blue-600 hover:bg-blue-500 text-white rounded transition-colors"
            >
              <Download className="w-3.5 h-3.5" />
              Export JSON
            </a>
          </div>
        </header>

        <main className="flex-1 p-6 max-w-[1440px] w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
