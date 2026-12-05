"use client";

import React from "react";
import Link from "next/link";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { ArrowUpRight, AlertTriangle, CheckCircle2, ShieldCheck } from "lucide-react";
import { ProvenanceBadge } from "./ProvenanceBadge";
import { fmtNum } from "@/lib/format";

interface OverviewProps {
  meta: Record<string, string>;
  topNiches: Array<{
    slug: string;
    name: string;
    category: string;
    weighted_total: number;
    rank_overall: number;
    rank_fastest_ypp: number;
    rank_long_term_revenue: number;
    shortlisted: number;
    small_10k_repeatable_channels: number;
    small_repeatable_channels: number;
    small_30d_breakouts: number;
    median_views_per_day: number;
    score_safety: number;
    confidence: string;
    confidence_score: number;
    vidiq_validated: number;
    rpm_tier: string;
    format_focus: string;
  }>;
  formatStats: Array<{
    format: string;
    cnt: number;
    avg_views: number;
    avg_vpd: number;
    small_breakouts: number;
  }>;
  strategy: {
    audit_impact_note?: string;
    executive_verdict: {
      A_best_overall: { title: string; niche_slug: string; why_it_won: string };
      B_fastest_monetization: { title: string; niche_slug: string };
      C_best_long_term_business: { title: string; niche_slug: string };
      D_best_alternative: { title: string; niche_slug: string };
    };
    epistemic_ledger?: {
      verified_facts: string[];
      estimates: string[];
      assumptions: string[];
      unresolved_uncertainties: string[];
    };
  } | null;
  auditSummary?: {
    channels?: { valid_retained: number; excluded_total: number; reclassified_to_true_niche: number; repeatable_valid_le_50k: number; repeatable_valid_lt_10k: number };
    videos?: { raw_rows: number; unique_videos: number; audit_valid_english_unique: number; stale_over_90d_excluded_from_window_stats: number; vidiq_vph_populated: number };
    deep_analyses?: { with_transcript: number; metadata_visual_only: number; flagship_storyboards: number };
  };
}

export function OverviewClient({ meta, topNiches, formatStats, strategy, auditSummary }: OverviewProps) {
  const chartData = topNiches.map((n) => ({
    name: n.slug.replace(/-/g, " ").slice(0, 18),
    score: n.weighted_total,
    smallChannels: n.small_repeatable_channels,
    under10k: n.small_10k_repeatable_channels,
  }));

  const dqBadge = (lvl: string) => {
    if (lvl === "High") return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
    if (lvl === "Medium-High") return "bg-blue-500/10 text-blue-400 border-blue-500/30";
    return "bg-amber-500/10 text-amber-400 border-amber-500/30";
  };

  return (
    <div className="space-y-6">
      {/* KPI Strip */}
      <div className="grid grid-cols-2 lg:grid-cols-6 gap-3">
        {[
          { label: "Niches Audited", val: meta.total_niches || "23", sub: "13 vidIQ · 10 unaudited", prov: "observed" as const },
          {
            label: "Channels Audited",
            val: `${meta.valid_channels_count || "128"} / ${meta.total_channels_sampled || "195"}`,
            sub: `${meta.small_10k_repeatable_channels || "31"} <10K rep · ${meta.excluded_channels_count || "67"} excluded`,
            prov: "calculated" as const,
          },
          {
            label: "Unique Videos",
            val: meta.unique_videos || "741",
            sub: `${meta.valid_niche_videos_90d || "575"} valid 90d (from ${meta.raw_video_rows || "760"})`,
            prov: "observed" as const,
          },
          {
            label: "Deep Video Audits",
            val: meta.deep_analyses_count || "60",
            sub: `${meta.transcript_available_count || "39"} transcript · ${meta.metadata_visual_only_count || "21"} visual-only`,
            prov: "observed" as const,
          },
          {
            label: "vidIQ Coverage",
            val: `${meta.vidiq_search_queries_count || "13"}/23 · ${meta.vidiq_vph_populated_count || "18"}/741`,
            sub: "Search (57%) · Video VPH (2.4%)",
            prov: "vidiq" as const,
          },
          { label: "Strict Windows", val: "30d / 90d", sub: `${meta.stale_over_90d_excluded || "37"} >90d stale excluded`, prov: "observed" as const },
        ].map((kpi) => (
          <div key={kpi.label} className="bg-[#111113] border border-[#27272A] rounded p-3.5 flex flex-col justify-between">
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-medium uppercase tracking-wider text-[#A1A1AA]">{kpi.label}</span>
              <ProvenanceBadge type={kpi.prov} />
            </div>
            <div className="mt-2 text-lg font-semibold font-mono tabular-nums text-[#FAFAFA]">
              {kpi.val}
            </div>
            <div className="mt-1 text-[11px] text-[#71717A] truncate">{kpi.sub}</div>
          </div>
        ))}
      </div>

      {/* Decisive Recommendation Banner */}
      {strategy && (
        <div className="bg-[#111113] border border-[#27272A] rounded p-5 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[#27272A]">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-blue-400" />
              <h2 className="text-sm font-semibold text-[#FAFAFA]">
                Audited Primary Strategy: {strategy.executive_verdict.A_best_overall.title}
              </h2>
            </div>
            <Link
              href="/strategy"
              className="inline-flex items-center gap-1 text-xs font-medium text-blue-400 hover:underline"
            >
              Inspect Audited Strategy & 5-Niche Validation <ArrowUpRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          {strategy.audit_impact_note && (
            <div className="p-2.5 bg-blue-500/10 border border-blue-500/30 rounded text-[11px] text-[#E4E4E7] leading-relaxed">
              <strong className="text-blue-400">Audit Validation Summary:</strong> {strategy.audit_impact_note}
            </div>
          )}
          <p className="text-xs leading-relaxed text-[#A1A1AA]">
            {strategy.executive_verdict.A_best_overall.why_it_won}
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
            <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
              <div className="text-[10px] font-semibold uppercase tracking-wider text-[#71717A]">B. Fastest YPP Route</div>
              <div className="mt-1 font-medium text-[#FAFAFA]">{strategy.executive_verdict.B_fastest_monetization.title}</div>
            </div>
            <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
              <div className="text-[10px] font-semibold uppercase tracking-wider text-[#71717A]">C. Best Long-Term Business</div>
              <div className="mt-1 font-medium text-[#FAFAFA]">{strategy.executive_verdict.C_best_long_term_business.title}</div>
            </div>
            <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
              <div className="text-[10px] font-semibold uppercase tracking-wider text-[#71717A]">D. Best Code-Moat Alternative</div>
              <div className="mt-1 font-medium text-[#FAFAFA]">{strategy.executive_verdict.D_best_alternative.title}</div>
            </div>
          </div>
        </div>
      )}

      {/* Charts + Format Comparison */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 bg-[#111113] border border-[#27272A] rounded p-4">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h2 className="text-sm font-semibold text-[#FAFAFA]">Top Ranked & Benchmark Niches — Score vs Valid Repeatable Channels</h2>
              <p className="text-[11px] text-[#71717A]">Orthogonal 9-criterion score (1–10) & verified repeatable &lt;=50K / &lt;10K channels</p>
            </div>
            <ProvenanceBadge type="estimate" label="Audited Weighted Index" />
          </div>
          <div className="h-[270px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 16, left: -12, bottom: 24 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#27272A" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 10, fill: "#A1A1AA" }} stroke="#27272A" angle={-18} textAnchor="end" interval={0} />
                <YAxis tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" domain={[0, 11]} />
                <Tooltip contentStyle={{ fontSize: 12, backgroundColor: "#111113", borderColor: "#27272A", color: "#FAFAFA" }} />
                <Bar dataKey="score" name="Weighted Score (/10)" fill="#3B82F6" radius={[2, 2, 0, 0]} />
                <Bar dataKey="smallChannels" name="Valid <=50k Repeatable" fill="#10B981" radius={[2, 2, 0, 0]} />
                <Bar dataKey="under10k" name="Valid <10k Repeatable" fill="#F59E0B" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Shorts vs Long-Form Empirical Summary */}
        <div className="bg-[#111113] border border-[#27272A] rounded p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-sm font-semibold text-[#FAFAFA]">Long-Form vs Shorts (Valid 90d Sample)</h2>
              <ProvenanceBadge type="observed" />
            </div>
            <div className="space-y-3">
              {formatStats.map((fs) => (
                <div key={fs.format} className="p-3 bg-[#18181B] border border-[#27272A] rounded">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold uppercase tracking-wide text-[#FAFAFA]">
                      {fs.format === "long_form" ? "Long-Form" : "YouTube Shorts"}
                    </span>
                    <span className="text-xs font-mono tabular-nums text-[#A1A1AA]">{fs.cnt} valid unique</span>
                  </div>
                  <div className="mt-2 grid grid-cols-3 gap-2 text-[11px]">
                    <div>
                      <div className="text-[#71717A]">Avg Views</div>
                      <div className="font-mono font-semibold tabular-nums text-[#FAFAFA]">{fmtNum(fs.avg_views)}</div>
                    </div>
                    <div>
                      <div className="text-[#71717A]">Avg Views/Day</div>
                      <div className="font-mono font-semibold tabular-nums text-[#FAFAFA]">{fmtNum(fs.avg_vpd)}</div>
                    </div>
                    <div>
                      <div className="text-[#71717A]">&lt;=50K Breakouts</div>
                      <div className="font-mono font-semibold tabular-nums text-[#FAFAFA]">{fs.small_breakouts}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-[#27272A] text-[11px] text-[#A1A1AA] leading-relaxed">
            <strong className="text-[#FAFAFA]">YPP Bottleneck Correction:</strong> Long-Form clears 4,000 watch hrs in ~50k views (~M2–M4), while Shorts needs 10M views/90d. However, observed &lt;10K faceless survival channels convert ~1.1–4.3 subs/1k—making <strong className="text-[#FAFAFA]">1,000 subscribers</strong> the real Year-1 bottleneck.
          </div>
        </div>
      </div>

      {/* Top 5 Shortlisted Niches + Benchmarks Matrix */}
      <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
        <div className="px-4 py-3 border-b border-[#27272A] flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">Audited Top 5 Shortlist & Key Comparison Benchmarks</h2>
            <p className="text-[11px] text-[#71717A]">Includes #1 Long-Term Revenue (3D Engineering) and #9 Animated Storytelling (post-audit shift)</p>
          </div>
          <Link href="/niches" className="text-xs font-medium text-blue-400 hover:underline">
            Explore all 23 niches + sensitivity →
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[11px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2.5 px-3 font-medium">Rank</th>
                <th className="py-2.5 px-3 font-medium">Niche</th>
                <th className="py-2.5 px-3 font-medium text-right">Score</th>
                <th className="py-2.5 px-3 font-medium text-right">&lt;10K / &lt;=50K Rep</th>
                <th className="py-2.5 px-3 font-medium text-right">Fast YPP / LT Rev</th>
                <th className="py-2.5 px-3 font-medium">Data Quality</th>
                <th className="py-2.5 px-3 font-medium">Uncertain RPM Est.</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {topNiches.map((n) => (
                <tr key={n.slug} className="hover:bg-[#18181B]">
                  <td className="py-2.5 px-3 font-mono tabular-nums text-[#FAFAFA] whitespace-nowrap">
                    #{n.rank_overall} {n.shortlisted ? <span className="ml-1 px-1.5 py-0.5 text-[10px] bg-blue-500/10 text-blue-400 border border-blue-500/30 rounded">Top 5</span> : null}
                  </td>
                  <td className="py-2.5 px-3 font-medium text-[#FAFAFA]">
                    <div>{n.name}</div>
                    <div className="text-[11px] text-[#71717A]">{n.format_focus}</div>
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono font-semibold tabular-nums text-[#FAFAFA]">{n.weighted_total.toFixed(2)}</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#FAFAFA]">{n.small_10k_repeatable_channels} / {n.small_repeatable_channels}</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#A1A1AA]">#{n.rank_fastest_ypp} / #{n.rank_long_term_revenue}</td>
                  <td className="py-2.5 px-3">
                    <div className="flex items-center gap-1.5">
                      <span className={`px-1.5 py-0.5 text-[10px] font-medium border rounded ${dqBadge(n.confidence)}`}>
                        {n.confidence} ({n.confidence_score}%)
                      </span>
                      {!n.vidiq_validated && (
                        <span className="px-1.5 py-0.5 text-[10px] bg-zinc-800 text-zinc-400 border border-zinc-700 rounded">
                          No vidIQ
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="py-2.5 px-3 text-[#A1A1AA]">{n.rpm_tier}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Explicit Epistemic Ledger: Verified Facts vs Estimates vs Assumptions vs Uncertainties */}
      {strategy?.epistemic_ledger && (
        <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
          <div className="flex items-center justify-between border-b border-[#27272A] pb-2.5">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
              <h2 className="text-sm font-semibold text-[#FAFAFA]">Epistemic Ledger: Verified Facts, Estimates, Assumptions & Uncertainties</h2>
            </div>
            {auditSummary?.videos && (
              <span className="font-mono text-[11px] text-[#71717A]">
                {auditSummary.videos.unique_videos} unique vids · {auditSummary.channels?.valid_retained}/{auditSummary.channels?.valid_retained ? auditSummary.channels.valid_retained + auditSummary.channels.excluded_total : 195} valid channels
              </span>
            )}
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-3 bg-[#18181B] border border-emerald-500/20 rounded space-y-1.5">
              <div className="font-semibold text-emerald-400">Verified Facts (Observed)</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1 leading-relaxed">
                {strategy.epistemic_ledger.verified_facts.map((x, i) => <li key={i}>{x}</li>)}
              </ul>
            </div>
            <div className="p-3 bg-[#18181B] border border-amber-500/20 rounded space-y-1.5">
              <div className="font-semibold text-amber-400">Modeled Estimates (Uncertain)</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1 leading-relaxed">
                {strategy.epistemic_ledger.estimates.map((x, i) => <li key={i}>{x}</li>)}
              </ul>
            </div>
            <div className="p-3 bg-[#18181B] border border-blue-500/20 rounded space-y-1.5">
              <div className="font-semibold text-blue-400">Strategic & Creator Assumptions</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1 leading-relaxed">
                {strategy.epistemic_ledger.assumptions.map((x, i) => <li key={i}>{x}</li>)}
              </ul>
            </div>
            <div className="p-3 bg-[#18181B] border border-rose-500/20 rounded space-y-1.5">
              <div className="flex items-center gap-1.5 font-semibold text-rose-400">
                <AlertTriangle className="w-3.5 h-3.5" /> Unresolved Uncertainties & Data Gaps
              </div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1 leading-relaxed">
                {strategy.epistemic_ledger.unresolved_uncertainties.map((x, i) => <li key={i}>{x}</li>)}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
