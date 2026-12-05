"use client";

import React, { useMemo, useState } from "react";
import { ChevronDown, ChevronRight, Download, ExternalLink, Search } from "lucide-react";
import { fmtNum, fmtRatio } from "@/lib/format";

export interface ChannelItem {
  channel_id: string;
  channel_name: string;
  channel_url: string;
  primary_niche: string;
  original_niche?: string;
  audited_niche?: string | null;
  audit_status?: string;
  audit_valid?: boolean;
  audit_reason?: string;
  dominant_format?: string;
  narration_profile?: string;
  subscriber_count: number | null;
  channel_tier: string;
  recent_sampled_count: number;
  median_views: number | null;
  mean_views: number | null;
  max_views: number | null;
  strong_hits_20k: number;
  outlier_hits_2x_subs: number;
  repeatability_status: string;
  best_discovered_views: number | null;
  best_views_to_subs: number | null;
  vidiq_total_views_display?: string | null;
  vidiq_total_uploads?: number | null;
  recent_videos: Array<{
    video_id: string;
    title: string;
    url: string;
    view_count: number | null;
    duration_sec: number | null;
    tab: string;
  }>;
  collected_at: string;
}

const REP_BADGE: Record<string, string> = {
  repeatable_model: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
  moderate_consistency: "bg-blue-500/10 text-blue-400 border-blue-500/30",
  isolated_viral: "bg-amber-500/10 text-amber-400 border-amber-500/30",
  low_traction: "bg-zinc-800 text-zinc-400 border-zinc-700",
  insufficient_data: "bg-zinc-900 text-zinc-500 border-zinc-800",
};

const AUDIT_BADGE: Record<string, string> = {
  verified_valid: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
  reclassified: "bg-blue-500/10 text-blue-400 border-blue-500/30",
  excluded_off_topic: "bg-rose-500/10 text-rose-400 border-rose-500/30",
  excluded_meta_tutorial: "bg-amber-500/10 text-amber-400 border-amber-500/30",
  excluded_non_english: "bg-zinc-800 text-zinc-400 border-zinc-700",
};

export function ChannelsClient({
  channels,
  niches,
}: {
  channels: ChannelItem[];
  niches: Array<{ slug: string; name: string }>;
}) {
  const [q, setQ] = useState("");
  const [niche, setNiche] = useState("all");
  const [tier, setTier] = useState("all");
  const [rep, setRep] = useState("all");
  const [auditFilter, setAuditFilter] = useState("valid");
  const [expanded, setExpanded] = useState<string | null>(channels[0]?.channel_id || null);

  const filtered = useMemo(() => {
    const low = q.trim().toLowerCase();
    return channels.filter((c) => {
      if (auditFilter === "valid" && !c.audit_valid) return false;
      if (auditFilter === "excluded" && c.audit_valid) return false;
      if (auditFilter !== "all" && auditFilter !== "valid" && auditFilter !== "excluded" && c.audit_status !== auditFilter) return false;
      if (niche !== "all" && c.audited_niche !== niche && c.original_niche !== niche) return false;
      if (tier === "under_10k" && !["nano_<1k", "emerging_1k_10k"].includes(c.channel_tier)) return false;
      if (tier === "small_all" && !["nano_<1k", "emerging_1k_10k", "small_10k_50k"].includes(c.channel_tier)) return false;
      if (tier !== "all" && tier !== "small_all" && tier !== "under_10k" && c.channel_tier !== tier) return false;
      if (rep !== "all" && c.repeatability_status !== rep) return false;
      if (low && !c.channel_name.toLowerCase().includes(low) && !(c.audited_niche || c.primary_niche).includes(low) && !(c.original_niche || "").includes(low)) return false;
      return true;
    });
  }, [channels, q, niche, tier, rep, auditFilter]);

  return (
    <div className="space-y-4">
      <div className="bg-[#111113] border border-[#27272A] rounded p-4 flex flex-wrap items-center gap-2.5 justify-between">
        <div className="flex flex-wrap items-center gap-2 flex-1">
          <div className="relative w-56">
            <Search className="w-3.5 h-3.5 text-[#71717A] absolute left-2.5 top-2.5" />
            <input
              type="text"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search channel name..."
              className="w-full pl-8 pr-3 py-1.5 text-xs border border-[#27272A] rounded bg-[#18181B] text-[#FAFAFA] placeholder:text-[#71717A] focus:outline-none focus:border-blue-500"
            />
          </div>

          <select value={auditFilter} onChange={(e) => setAuditFilter(e.target.value)} className="text-xs border border-[#27272A] rounded px-2.5 py-1.5 bg-[#18181B] text-[#FAFAFA]">
            <option value="valid">Valid Niche Only (128)</option>
            <option value="all">All 195 Sampled Channels</option>
            <option value="reclassified">Reclassified Valid (23)</option>
            <option value="excluded">All Excluded Noise (67)</option>
            <option value="excluded_off_topic">Excluded Off-Topic (45)</option>
            <option value="excluded_meta_tutorial">Excluded Meta-AI Tutorials (11)</option>
            <option value="excluded_non_english">Excluded Non-EN/Regional (11)</option>
          </select>

          <select value={niche} onChange={(e) => setNiche(e.target.value)} className="text-xs border border-[#27272A] rounded px-2.5 py-1.5 bg-[#18181B] text-[#FAFAFA]">
            <option value="all">All Audited Niches</option>
            {niches.map((n) => (
              <option key={n.slug} value={n.slug}>{n.name}</option>
            ))}
          </select>

          <select value={tier} onChange={(e) => setTier(e.target.value)} className="text-xs border border-[#27272A] rounded px-2.5 py-1.5 bg-[#18181B] text-[#FAFAFA]">
            <option value="all">All Subscriber Tiers</option>
            <option value="under_10k">Under 10K (&lt;1K + 1K–10K)</option>
            <option value="small_all">All Small (&lt;=50K subs)</option>
            <option value="nano_<1k">Nano (&lt;1K)</option>
            <option value="emerging_1k_10k">Emerging (1K–10K)</option>
            <option value="small_10k_50k">Small (10K–50K)</option>
            <option value="mid_50k_250k">Mid (50K–250K)</option>
            <option value="established_250k_plus">Established (250K+)</option>
          </select>

          <select value={rep} onChange={(e) => setRep(e.target.value)} className="text-xs border border-[#27272A] rounded px-2.5 py-1.5 bg-[#18181B] text-[#FAFAFA]">
            <option value="all">All Repeatability</option>
            <option value="repeatable_model">Repeatable Model</option>
            <option value="moderate_consistency">Moderate Consistency</option>
            <option value="isolated_viral">Isolated Viral</option>
            <option value="low_traction">Low Traction</option>
          </select>
        </div>

        <div className="flex items-center gap-3 text-xs">
          <span className="font-mono text-[#71717A] tabular-nums">{filtered.length} / {channels.length} channels</span>
          <a href="/api/export/csv?table=channels" className="inline-flex items-center gap-1 px-2.5 py-1.5 border border-[#27272A] bg-[#18181B] text-[#FAFAFA] rounded hover:bg-[#27272A]">
            <Download className="w-3.5 h-3.5" /> CSV
          </a>
        </div>
      </div>

      <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2.5 px-3">Channel</th>
                <th className="py-2.5 px-3">Audited Niche</th>
                <th className="py-2.5 px-3">Audit Status</th>
                <th className="py-2.5 px-3 text-right">Subs</th>
                <th className="py-2.5 px-3 text-right">Median Views</th>
                <th className="py-2.5 px-3 text-right">Max Views</th>
                <th className="py-2.5 px-3 text-right">Hits &gt;=20K</th>
                <th className="py-2.5 px-3">Repeatability</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {filtered.map((c) => {
                const isOpen = expanded === c.channel_id;
                const st = c.audit_status || "verified_valid";
                return (
                  <React.Fragment key={c.channel_id}>
                    <tr
                      onClick={() => setExpanded(isOpen ? null : c.channel_id)}
                      className={`cursor-pointer ${isOpen ? "bg-blue-500/10" : "hover:bg-[#18181B]"}`}
                    >
                      <td className="py-2.5 px-3 font-medium text-[#FAFAFA]">
                        <div className="flex items-center gap-1.5">
                          {isOpen ? <ChevronDown className="w-3.5 h-3.5 shrink-0 text-[#A1A1AA]" /> : <ChevronRight className="w-3.5 h-3.5 shrink-0 text-[#A1A1AA]" />}
                          <a
                            href={c.channel_url}
                            target="_blank"
                            rel="noreferrer"
                            onClick={(e) => e.stopPropagation()}
                            className="hover:text-blue-400 inline-flex items-center gap-1"
                          >
                            {c.channel_name}
                            <ExternalLink className="w-3 h-3 text-[#71717A]" />
                          </a>
                        </div>
                        <div className="pl-5 text-[10px] text-[#71717A] font-mono">
                          {c.channel_tier} · {c.dominant_format || "lf"} · {c.narration_profile || "unverified"}
                        </div>
                      </td>
                      <td className="py-2.5 px-3 font-mono text-[11px] text-[#A1A1AA]">
                        <div>{c.audited_niche || "Excluded"}</div>
                        {c.original_niche && c.original_niche !== c.audited_niche && (
                          <div className="text-[10px] text-[#71717A]">was: {c.original_niche}</div>
                        )}
                      </td>
                      <td className="py-2.5 px-3">
                        <span className={`px-1.5 py-0.5 text-[10px] font-medium border rounded ${AUDIT_BADGE[st] || AUDIT_BADGE.excluded_non_english}`}>
                          {st.replace(/_/g, " ")}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#A1A1AA]">{fmtNum(c.subscriber_count)}</td>
                      <td className="py-2.5 px-3 text-right font-mono font-semibold tabular-nums text-[#FAFAFA]">{fmtNum(c.median_views)}</td>
                      <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#A1A1AA]">{fmtNum(c.max_views)}</td>
                      <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#FAFAFA]">
                        {c.strong_hits_20k} <span className="text-[10px] text-[#71717A]">/ {c.recent_sampled_count}</span>
                      </td>
                      <td className="py-2.5 px-3">
                        <span className={`px-1.5 py-0.5 text-[10px] font-medium border rounded ${REP_BADGE[c.repeatability_status] || REP_BADGE.insufficient_data}`}>
                          {c.repeatability_status.replace(/_/g, " ")}
                        </span>
                      </td>
                    </tr>
                    {isOpen && (
                      <tr className="bg-[#18181B]">
                        <td colSpan={8} className="p-4 border-t border-[#27272A] space-y-2.5">
                          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                            <div>
                              <span className="font-semibold text-[#FAFAFA]">Audit Disposition: </span>
                              <span className="text-[#A1A1AA]">{c.audit_reason || "Verified."}</span>
                            </div>
                            <span className="text-[11px] font-mono text-[#71717A]">
                              Best Ratio: {fmtRatio(c.best_views_to_subs)} · Collected: {c.collected_at?.slice(0, 10)}
                              {c.vidiq_total_views_display ? ` · vidIQ Total Views: ${c.vidiq_total_views_display}` : ""}
                            </span>
                          </div>
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
                            {(c.recent_videos || []).slice(0, 9).map((rv) => (
                              <a
                                key={rv.video_id}
                                href={rv.url}
                                target="_blank"
                                rel="noreferrer"
                                className="p-2 bg-[#111113] border border-[#27272A] rounded hover:border-blue-500 flex items-center justify-between gap-2 text-xs"
                              >
                                <span className="truncate text-[#FAFAFA]">{rv.title}</span>
                                <span className="font-mono text-[11px] text-[#A1A1AA] shrink-0 tabular-nums">
                                  {fmtNum(rv.view_count)}
                                </span>
                              </a>
                            ))}
                          </div>
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
