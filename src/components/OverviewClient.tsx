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
import { ArrowUpRight, AlertTriangle, CheckCircle2 } from "lucide-react";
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
    small_repeatable_channels: number;
    small_30d_breakouts: number;
    median_views_per_day: number;
    score_safety: number;
    confidence: string;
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
    executive_verdict: {
      A_best_overall: { title: string; niche_slug: string; why_it_won: string };
      B_fastest_monetization: { title: string; niche_slug: string };
      C_best_long_term_business: { title: string; niche_slug: string };
      D_best_alternative: { title: string; niche_slug: string };
    };
  } | null;
}

export function OverviewClient({ meta, topNiches, formatStats, strategy }: OverviewProps) {
  const chartData = topNiches.map((n) => ({
    name: n.slug.replace(/-/g, " ").slice(0, 18),
    score: n.weighted_total,
    smallChannels: n.small_repeatable_channels,
  }));

  return (
    <div className="space-y-6">
      {/* KPI Strip */}
      <div className="grid grid-cols-2 lg:grid-cols-6 gap-3">
        {[
          { label: "Niches Audited", val: meta.total_niches || "23", sub: "18 initial + 5 expansion", prov: "observed" as const },
          { label: "Channels Sampled", val: meta.total_channels_sampled || "195", sub: `${meta.small_repeatable_channels || "99"} small repeatable (<=50k)`, prov: "calculated" as const },
          { label: "Videos Collected", val: meta.total_video_rows || "760", sub: `${meta.english_tier1_rows || "693"} English Tier-1`, prov: "observed" as const },
          { label: "Deep Video Audits", val: meta.deep_analyses_count || "60", sub: `${meta.flagship_storyboards_count || "18"} storyboard sheets`, prov: "observed" as const },
          { label: "vidIQ Audits", val: `${meta.vidiq_search_queries_count || "13"} / ${meta.vidiq_watch_audits_count || "18"}`, sub: "Search / Watch companion", prov: "vidiq" as const },
          { label: "Research Window", val: "30d / 90d", sub: "Anchor: 2026-12-05", prov: "observed" as const },
        ].map((kpi) => (
          <div key={kpi.label} className="bg-[#111113] border border-[#27272A] rounded p-3.5 flex flex-col justify-between">
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-medium uppercase tracking-wider text-[#A1A1AA]">{kpi.label}</span>
              <ProvenanceBadge type={kpi.prov} />
            </div>
            <div className="mt-2 text-xl font-semibold font-mono tabular-nums text-[#FAFAFA]">
              {kpi.val}
            </div>
            <div className="mt-1 text-[11px] text-[#71717A] truncate">{kpi.sub}</div>
          </div>
        ))}
      </div>

      {/* Decisive Recommendation Banner */}
      {strategy && (
        <div className="bg-[#111113] border border-[#27272A] rounded p-5">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[#27272A]">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-blue-400" />
              <h2 className="text-sm font-semibold text-[#FAFAFA]">
                Decisive Primary Opportunity: {strategy.executive_verdict.A_best_overall.title}
              </h2>
            </div>
            <Link
              href="/strategy"
              className="inline-flex items-center gap-1 text-xs font-medium text-blue-400 hover:underline"
            >
              Open 30-Day Launch Plan <ArrowUpRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <p className="mt-3 text-xs leading-relaxed text-[#A1A1AA]">
            {strategy.executive_verdict.A_best_overall.why_it_won}
          </p>
          <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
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
              <h2 className="text-sm font-semibold text-[#FAFAFA]">Top Ranked Niches — Analytical Score vs Small Repeatable Channels</h2>
              <p className="text-[11px] text-[#71717A]">Weighted 9-criterion score (1–10) & observed repeatable &lt;=50K channels</p>
            </div>
            <ProvenanceBadge type="estimate" label="Weighted Index" />
          </div>
          <div className="h-[270px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 16, left: -12, bottom: 24 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#27272A" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 10, fill: "#A1A1AA" }} stroke="#27272A" angle={-18} textAnchor="end" interval={0} />
                <YAxis tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" domain={[0, 12]} />
                <Tooltip contentStyle={{ fontSize: 12, backgroundColor: "#111113", borderColor: "#27272A", color: "#FAFAFA" }} />
                <Bar dataKey="score" name="Weighted Score (/10)" fill="#3B82F6" radius={[2, 2, 0, 0]} />
                <Bar dataKey="smallChannels" name="Small Repeatable Channels (<=50k)" fill="#10B981" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Shorts vs Long-Form Empirical Summary */}
        <div className="bg-[#111113] border border-[#27272A] rounded p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-sm font-semibold text-[#FAFAFA]">Long-Form vs Shorts Sample</h2>
              <ProvenanceBadge type="observed" />
            </div>
            <div className="space-y-3">
              {formatStats.map((fs) => (
                <div key={fs.format} className="p-3 bg-[#18181B] border border-[#27272A] rounded">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold uppercase tracking-wide text-[#FAFAFA]">
                      {fs.format === "long_form" ? "Long-Form" : "YouTube Shorts"}
                    </span>
                    <span className="text-xs font-mono tabular-nums text-[#A1A1AA]">{fs.cnt} English videos</span>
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
            <strong className="text-[#FAFAFA]">Empirical Takeaway:</strong> Shorts deliver huge raw discovery bursts, but Tier-2 ad monetization requires 10M views/90d at ~$0.06–$0.22 RPM. Long-form requires ~50K views (4,000 watch hrs) and unlocks ~$4.20–$16.50+ Tier-1 RPM.
          </div>
        </div>
      </div>

      {/* Top 5 Shortlisted Niches Matrix */}
      <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
        <div className="px-4 py-3 border-b border-[#27272A] flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">Shortlisted Opportunities & Benchmarks</h2>
            <p className="text-[11px] text-[#71717A]">Top 5 overall shortlisted niches plus #1 Long-Term Revenue and Code-Moat benchmarks</p>
          </div>
          <Link href="/niches" className="text-xs font-medium text-blue-400 hover:underline">
            Explore all 23 niches →
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[11px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2.5 px-3 font-medium">Rank</th>
                <th className="py-2.5 px-3 font-medium">Niche</th>
                <th className="py-2.5 px-3 font-medium text-right">Score</th>
                <th className="py-2.5 px-3 font-medium text-right">Fast YPP</th>
                <th className="py-2.5 px-3 font-medium text-right">LT Rev</th>
                <th className="py-2.5 px-3 font-medium text-right">&lt;=50K Repeatable</th>
                <th className="py-2.5 px-3 font-medium text-right">30d Breakouts</th>
                <th className="py-2.5 px-3 font-medium text-right">Safety</th>
                <th className="py-2.5 px-3 font-medium">Est. RPM Tier</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {topNiches.map((n) => (
                <tr key={n.slug} className="hover:bg-[#18181B]">
                  <td className="py-2.5 px-3 font-mono tabular-nums text-[#FAFAFA]">
                    #{n.rank_overall} {n.shortlisted ? <span className="ml-1 px-1.5 py-0.5 text-[10px] bg-blue-500/10 text-blue-400 border border-blue-500/30 rounded">Top 5</span> : null}
                  </td>
                  <td className="py-2.5 px-3 font-medium text-[#FAFAFA]">
                    <div>{n.name}</div>
                    <div className="text-[11px] text-[#71717A]">{n.format_focus}</div>
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono font-semibold tabular-nums text-[#FAFAFA]">{n.weighted_total.toFixed(2)}</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#A1A1AA]">#{n.rank_fastest_ypp}</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#A1A1AA]">#{n.rank_long_term_revenue}</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#FAFAFA]">{n.small_repeatable_channels}</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#FAFAFA]">{n.small_30d_breakouts}</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#FAFAFA]">{n.score_safety.toFixed(1)}/10</td>
                  <td className="py-2.5 px-3 text-[#A1A1AA]">{n.rpm_tier}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Key Trends & Research Limitations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-2.5">
          <h2 className="text-sm font-semibold text-[#FAFAFA]">Key Observed Market Patterns (30d & 90d)</h2>
          <ul className="text-xs text-[#A1A1AA] space-y-2 list-disc pl-4 leading-relaxed">
            <li>
              <strong className="text-[#FAFAFA]">Stylized 3D/2D outperforms photorealistic CGI on ROI:</strong> Storyboard audits of 18 flagships proved tiny breakout channels (<em>Mr. Extinct</em> 1.67K subs, <em>Extinction Shift</em> 815 subs, <em>Exploded Works</em> 22.5K subs) rely on low-poly Blender rigs or 2D vector cutouts + Remotion HUD gauges—not expensive VFX.
            </li>
            <li>
              <strong className="text-[#FAFAFA]">Tight 164–173 WPM pacing across top long-form explainers:</strong> Transcript word counts divided by duration revealed 7/7 top narrated explainers cluster tightly at 164–173 WPM, while silent simulation loops (<em>PADLOX</em> at 8.3 WPM) face Inauthentic Content YPP risk.
            </li>
            <li>
              <strong className="text-[#FAFAFA]">Non-English & Clip-Spam Filtering Matters:</strong> Initial raw metrics inflated <em>Business/Finance</em> (South Asian regional breakouts) and <em>Pop Culture</em> (clip-repost Shorts). Filtering to Tier-1 English original models exposed true low-competition openings.
            </li>
          </ul>
        </div>

        <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-2.5">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            <h2 className="text-sm font-semibold text-[#FAFAFA]">Research Limitations & Integrity Disclosures</h2>
          </div>
          <ul className="text-xs text-[#A1A1AA] space-y-2 list-disc pl-4 leading-relaxed">
            <li>
              <strong className="text-[#FAFAFA]">Zero Personalization Bias:</strong> Logged-in Chrome homepage feed was strictly excluded; all 760 videos came from unauthenticated date-filtered search and hashtag endpoints, cross-checked via direct URL vidIQ audits.
            </li>
            <li>
              <strong className="text-[#FAFAFA]">Private Studio Metrics Unavailable:</strong> Actual CTR, retention curves, and creator RPM are private; modeled revenue and YPP timelines are explicitly labeled <ProvenanceBadge type="estimate" />.
            </li>
            <li>
              <strong className="text-[#FAFAFA]">Localized Subscriber Parsing Fix:</strong> Cross-checking <code className="text-[#FAFAFA]">yt-dlp</code> against vidIQ caught a UA-locale decimal parsing error on 15 channels (e.g., <em>Crimes New Roman</em> 663 → 66.3K; <em>DUST</em> 353 → 3.53M); verified 93 channels directly with <code className="text-[#FAFAFA]">en-US</code> headers.
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
}
