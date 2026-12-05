"use client";

import React, { useMemo, useState } from "react";
import {
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  ZAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { ChevronDown, ChevronRight, Download, ExternalLink, Search, SlidersHorizontal } from "lucide-react";
import { ProvenanceBadge } from "./ProvenanceBadge";
import { fmtNum } from "@/lib/format";

export interface NicheItem {
  slug: string;
  name: string;
  category: string;
  format_focus: string;
  rpm_tier: string;
  weighted_total: number;
  scores: Record<string, number>;
  ranks: {
    overall: number;
    fastest_ypp: number;
    long_term_revenue: number;
    difficulty_balance: number;
    new_creator: number;
    multi_channel: number;
  };
  sensitivity_scores?: Record<string, number>;
  sensitivity_ranks?: Record<string, number>;
  metrics: {
    english_videos: number;
    videos_30d: number;
    stale_over_90d_excluded: number;
    long_form_videos: number;
    shorts_videos: number;
    median_views: number;
    median_views_per_day: number;
    small_30d_breakouts: number;
    small_10k_repeatable_channels: number;
    small_repeatable_channels: number;
    sampled_channels: number;
    excluded_channels: number;
    winning_videos_10k_plus: number;
  };
  vidiq_search: {
    query: string;
    overall_score: number;
    overall_rating: string;
    volume: string;
    competition: string;
    avg_views: string;
    avg_subs: string;
    last_7_days: string;
  } | null;
  confidence: string;
  data_quality?: {
    level: string;
    score_0_100: number;
    vidiq_validated: boolean;
    valid_channels: number;
    excluded_channels: number;
    v90_count: number;
    v30_count: number;
    notes: string[];
  };
  score_breakdown?: Array<{
    criterion: string;
    key: string;
    score: number;
    weight: number;
    provenance: string;
    formula: string;
    inputs: string;
  }>;
  evidence_channels?: Array<{
    channel_id: string;
    channel_name: string;
    channel_url: string;
    subscriber_count: number | null;
    median_views: number | null;
    strong_hits_20k: number;
    repeatability_status: string;
    narration_profile?: string;
  }>;
  evidence_videos?: Array<{
    video_id: string;
    title: string;
    url: string;
    channel_name: string;
    view_count: number;
    subscriber_count: number | null;
    age_days: number;
    vph_display?: string | null;
  }>;
  risks: string[];
  shortlisted: boolean;
}

export interface SensitivityData {
  profiles?: Record<string, { label: string }>;
  top_5_by_profile?: Record<string, Array<{ rank: number; slug: string; name: string; score: number }>>;
}

type RankingMode = "overall" | "fastest_ypp" | "long_term_revenue" | "difficulty_balance" | "new_creator" | "multi_channel";

const RANK_MODES: Array<{ key: RankingMode; label: string }> = [
  { key: "overall", label: "Overall Score" },
  { key: "fastest_ypp", label: "Fastest YPP" },
  { key: "long_term_revenue", label: "Long-Term Ad Revenue" },
  { key: "difficulty_balance", label: "Difficulty / Opportunity Balance" },
  { key: "new_creator", label: "Best for New Creator" },
  { key: "multi_channel", label: "Multi-Channel Scaling" },
];

const DQ_BADGE: Record<string, string> = {
  High: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
  "Medium-High": "bg-blue-500/10 text-blue-400 border-blue-500/30",
  Medium: "bg-amber-500/10 text-amber-400 border-amber-500/30",
  Low: "bg-rose-500/10 text-rose-400 border-rose-500/30",
};

export function NichesClient({ niches, sensitivity }: { niches: NicheItem[]; sensitivity?: SensitivityData }) {
  const [query, setQuery] = useState("");
  const [rankMode, setRankMode] = useState<RankingMode>("overall");
  const [onlyShortlisted, setOnlyShortlisted] = useState(false);
  const [onlyVidiq, setOnlyVidiq] = useState(false);
  const [showSensitivity, setShowSensitivity] = useState(false);
  const [expanded, setExpanded] = useState<string | null>(niches[0]?.slug || null);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return niches
      .filter((n) => {
        if (onlyShortlisted && !n.shortlisted) return false;
        if (onlyVidiq && !n.vidiq_search) return false;
        if (q && !n.name.toLowerCase().includes(q) && !n.category.toLowerCase().includes(q) && !n.slug.includes(q)) return false;
        return true;
      })
      .sort((a, b) => a.ranks[rankMode] - b.ranks[rankMode]);
  }, [niches, query, rankMode, onlyShortlisted, onlyVidiq]);

  const scatterData = filtered.map((n) => ({
    name: n.name,
    opportunity: n.scores.new_channel_opportunity,
    competitionEase: n.scores.competition_ease,
    monetization: n.scores.monetization_potential * 25,
    total: n.weighted_total,
  }));

  return (
    <div className="space-y-5">
      {/* Controls & Ranking Mode Switcher */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="relative w-72">
            <Search className="w-3.5 h-3.5 text-[#71717A] absolute left-2.5 top-2.5" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filter niches or categories..."
              className="w-full pl-8 pr-3 py-1.5 text-xs border border-[#27272A] rounded bg-[#18181B] text-[#FAFAFA] placeholder:text-[#71717A] focus:outline-none focus:border-blue-500"
            />
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <label className="inline-flex items-center gap-1.5 text-xs text-[#A1A1AA] cursor-pointer">
              <input
                type="checkbox"
                checked={onlyShortlisted}
                onChange={(e) => setOnlyShortlisted(e.target.checked)}
                className="rounded border-[#27272A] bg-[#18181B]"
              />
              Top 5 Shortlist
            </label>
            <label className="inline-flex items-center gap-1.5 text-xs text-[#A1A1AA] cursor-pointer">
              <input
                type="checkbox"
                checked={onlyVidiq}
                onChange={(e) => setOnlyVidiq(e.target.checked)}
                className="rounded border-[#27272A] bg-[#18181B]"
              />
              vidIQ Validated (13/23)
            </label>
            <button
              onClick={() => setShowSensitivity((s) => !s)}
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs border border-[#27272A] bg-[#18181B] text-[#FAFAFA] rounded hover:bg-[#27272A]"
            >
              <SlidersHorizontal className="w-3.5 h-3.5 text-blue-400" /> {showSensitivity ? "Hide" : "Show"} Sensitivity Test
            </button>
            <a
              href="/api/export/csv?table=niches"
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs border border-[#27272A] bg-[#18181B] text-[#FAFAFA] rounded hover:bg-[#27272A]"
            >
              <Download className="w-3.5 h-3.5" /> CSV
            </a>
          </div>
        </div>

        <div className="flex flex-wrap gap-1.5 pt-2 border-t border-[#27272A]">
          <span className="text-[11px] font-medium text-[#71717A] mr-1 self-center">Ranking View:</span>
          {RANK_MODES.map((rm) => (
            <button
              key={rm.key}
              onClick={() => setRankMode(rm.key)}
              className={`px-2.5 py-1 text-xs font-medium rounded border transition-colors ${
                rankMode === rm.key
                  ? "bg-blue-600 text-white border-blue-500"
                  : "bg-[#18181B] text-[#A1A1AA] border-[#27272A] hover:bg-[#27272A] hover:text-[#FAFAFA]"
              }`}
            >
              {rm.label}
            </button>
          ))}
        </div>
      </div>

      {/* 5-Profile Weight Sensitivity Panel */}
      {showSensitivity && sensitivity?.top_5_by_profile && (
        <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-[#FAFAFA]">Weight Sensitivity Analysis (5 Alternative Weight Profiles)</h2>
              <p className="text-[11px] text-[#71717A]">
                Checks whether top niches hold their ranks when subjective weights are changed to equal or 100% empirical-only formulas.
              </p>
            </div>
            <ProvenanceBadge type="calculated" />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-5 gap-3 text-xs">
            {Object.entries(sensitivity.top_5_by_profile).map(([pkey, items]) => (
              <div key={pkey} className="p-3 bg-[#18181B] border border-[#27272A] rounded space-y-1.5">
                <div className="font-semibold text-blue-400 text-[11px]">
                  {sensitivity.profiles?.[pkey]?.label || pkey}
                </div>
                <ol className="space-y-1 font-mono text-[11px] text-[#A1A1AA]">
                  {items.map((it) => (
                    <li key={it.slug} className="flex justify-between gap-2">
                      <span className="truncate text-[#FAFAFA]">#{it.rank} {it.name}</span>
                      <span className="shrink-0">{it.score.toFixed(2)}</span>
                    </li>
                  ))}
                </ol>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Scatter Plot */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4">
        <div className="flex items-center justify-between mb-2">
          <div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">
              Opportunity Matrix: New-Channel Traction vs Competition Ease (Bubble = Monetization Potential)
            </h2>
            <p className="text-[11px] text-[#71717A]">
              Uses orthogonalized audited metrics (&lt;10k/&lt;=50k repeatable channels vs winning-video &gt;=10k competition ease).
            </p>
          </div>
          <ProvenanceBadge type="estimate" />
        </div>
        <div className="h-[240px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 12, right: 20, bottom: 16, left: -10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
              <XAxis type="number" dataKey="competitionEase" name="Competition Ease" domain={[2, 10.5]} tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" label={{ value: "Competition Ease (Winning Videos >=10k)", position: "insideBottom", offset: -8, fontSize: 11, fill: "#71717A" }} />
              <YAxis type="number" dataKey="opportunity" name="New Channel Opportunity" domain={[1, 10.5]} tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" />
              <ZAxis type="number" dataKey="monetization" range={[60, 260]} name="Monetization" />
              <Tooltip
                cursor={{ strokeDasharray: "3 3", stroke: "#52525B" }}
                content={({ active, payload }) => {
                  if (!active || !payload?.length) return null;
                  const d = payload[0].payload;
                  return (
                    <div className="bg-[#111113] border border-[#27272A] rounded p-2 text-xs shadow-lg">
                      <div className="font-semibold text-[#FAFAFA]">{d.name}</div>
                      <div className="font-mono text-[11px] text-[#A1A1AA]">
                        Score: {d.total} | Opp: {d.opportunity} | Comp Ease: {d.competitionEase}
                      </div>
                    </div>
                  );
                }}
              />
              <Scatter data={scatterData} fill="#3B82F6" fillOpacity={0.85} />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Comparison Table with Inspectable Evidence Drawer */}
      <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2.5 px-3">Rank</th>
                <th className="py-2.5 px-3">Niche (Click Row to Inspect Formulas & Evidence)</th>
                <th className="py-2.5 px-2 text-right">Total</th>
                <th className="py-2.5 px-2 text-right">Dem</th>
                <th className="py-2.5 px-2 text-right">Grw</th>
                <th className="py-2.5 px-2 text-right">NewCh</th>
                <th className="py-2.5 px-2 text-right">Cmp</th>
                <th className="py-2.5 px-2 text-right">Mon</th>
                <th className="py-2.5 px-2 text-right">Prod</th>
                <th className="py-2.5 px-2 text-right">Rep</th>
                <th className="py-2.5 px-2 text-right">Safe</th>
                <th className="py-2.5 px-2.5 text-right">&lt;10k / &lt;=50k</th>
                <th className="py-2.5 px-3">Data Quality</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {filtered.map((n) => {
                const isOpen = expanded === n.slug;
                const dq = n.data_quality;
                return (
                  <React.Fragment key={n.slug}>
                    <tr
                      onClick={() => setExpanded(isOpen ? null : n.slug)}
                      className={`cursor-pointer transition-colors ${isOpen ? "bg-blue-500/10" : "hover:bg-[#18181B]"}`}
                    >
                      <td className="py-2.5 px-3 font-mono tabular-nums whitespace-nowrap text-[#FAFAFA]">
                        <span className="inline-flex items-center gap-1">
                          {isOpen ? <ChevronDown className="w-3.5 h-3.5 text-[#A1A1AA]" /> : <ChevronRight className="w-3.5 h-3.5 text-[#A1A1AA]" />}
                          #{n.ranks[rankMode]}
                        </span>
                      </td>
                      <td className="py-2.5 px-3">
                        <div className="font-medium text-[#FAFAFA] flex items-center gap-2">
                          <span>{n.name}</span>
                          {n.shortlisted && (
                            <span className="px-1.5 py-0.5 text-[10px] bg-blue-500/10 text-blue-400 border border-blue-500/30 rounded">
                              Shortlist
                            </span>
                          )}
                        </div>
                        <div className="text-[11px] text-[#71717A]">{n.category} · {n.format_focus}</div>
                      </td>
                      <td className="py-2 px-2 text-right font-mono font-semibold tabular-nums text-[#FAFAFA]">{n.weighted_total.toFixed(2)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.current_demand.toFixed(1)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.growth_momentum.toFixed(1)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.new_channel_opportunity.toFixed(1)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.competition_ease.toFixed(1)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.monetization_potential.toFixed(1)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.production_feasibility.toFixed(1)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.repeatability.toFixed(1)}</td>
                      <td className="py-2 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.monetization_safety.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#FAFAFA]">
                        {n.metrics.small_10k_repeatable_channels} / {n.metrics.small_repeatable_channels}
                        <span className="text-[10px] text-[#71717A]"> ({n.metrics.sampled_channels}v)</span>
                      </td>
                      <td className="py-2.5 px-3">
                        <div className="flex flex-wrap items-center gap-1">
                          <span className={`px-1.5 py-0.5 text-[10px] font-medium border rounded ${DQ_BADGE[n.confidence] || DQ_BADGE.Medium}`}>
                            {n.confidence} {dq ? `${dq.score_0_100}%` : ""}
                          </span>
                          {!n.vidiq_search && (
                            <span className="px-1 py-0.5 text-[9px] bg-zinc-800 text-zinc-400 border border-zinc-700 rounded">
                              No vidIQ
                            </span>
                          )}
                        </div>
                      </td>
                    </tr>
                    {isOpen && (
                      <tr className="bg-[#18181B]">
                        <td colSpan={13} className="p-4 border-t border-[#27272A] space-y-4">
                          {/* Row 1: Telemetry, vidIQ, Sensitivity & Quality */}
                          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
                            <div className="space-y-1.5">
                              <div className="font-semibold text-[#FAFAFA]">Strict Window Sample Telemetry</div>
                              <div className="font-mono text-[11px] text-[#A1A1AA] space-y-1">
                                <div>90d Valid EN: {n.metrics.english_videos} (30d: {n.metrics.videos_30d} · Stale &gt;90d Excl: {n.metrics.stale_over_90d_excluded})</div>
                                <div>Format Split (90d): LF {n.metrics.long_form_videos} / SH {n.metrics.shorts_videos} · &gt;=10K Wins: {n.metrics.winning_videos_10k_plus}</div>
                                <div>Med Views (90d): {fmtNum(n.metrics.median_views)} | Med VPD: {fmtNum(n.metrics.median_views_per_day)}</div>
                                <div>Audited Channels: {n.metrics.sampled_channels} valid / {n.metrics.excluded_channels} excluded</div>
                                {n.sensitivity_ranks && (
                                  <div>5-Profile Rank Range: #{Math.min(...Object.values(n.sensitivity_ranks))} to #{Math.max(...Object.values(n.sensitivity_ranks))}</div>
                                )}
                              </div>
                            </div>
                            <div className="space-y-1.5">
                              <div className="flex items-center gap-2">
                                <span className="font-semibold text-[#FAFAFA]">vidIQ Search & Data Quality Notes</span>
                                <ProvenanceBadge type={n.vidiq_search ? "vidiq" : "unavailable"} />
                              </div>
                              {n.vidiq_search ? (
                                <div className="font-mono text-[11px] text-[#A1A1AA] space-y-1">
                                  <div>Query: &ldquo;{n.vidiq_search.query}&rdquo;</div>
                                  <div>Score: {n.vidiq_search.overall_score} ({n.vidiq_search.overall_rating}) | Vol: {n.vidiq_search.volume} | Comp: {n.vidiq_search.competition}</div>
                                  <div>Avg Views: {n.vidiq_search.avg_views} | Avg Subs: {n.vidiq_search.avg_subs} | 7d: {n.vidiq_search.last_7_days}</div>
                                </div>
                              ) : (
                                <div className="text-[11px] text-amber-400">Not independently validated by vidIQ Search Companion (10/23 unaudited set).</div>
                              )}
                              {dq?.notes && (
                                <ul className="list-disc pl-4 text-[11px] text-[#71717A] space-y-0.5 pt-1">
                                  {dq.notes.map((qn, idx) => <li key={idx}>{qn}</li>)}
                                </ul>
                              )}
                            </div>
                            <div className="space-y-1.5">
                              <div className="font-semibold text-[#FAFAFA]">Risks & Constraints</div>
                              <ul className="list-disc pl-4 text-[11px] text-[#A1A1AA] space-y-1">
                                {n.risks.map((r, i) => (
                                  <li key={i}>{r}</li>
                                ))}
                              </ul>
                            </div>
                          </div>

                          {/* Row 2: Formula & Provenance Score Breakdown */}
                          {n.score_breakdown && (
                            <div className="space-y-1.5">
                              <div className="font-semibold text-xs text-[#FAFAFA]">Inspectable Score Formulas & Raw Inputs</div>
                              <div className="overflow-x-auto border border-[#27272A] rounded bg-[#111113]">
                                <table className="w-full text-left text-[11px] border-collapse">
                                  <thead>
                                    <tr className="border-b border-[#27272A] text-[10px] uppercase text-[#71717A]">
                                      <th className="py-1.5 px-2.5">Criterion</th>
                                      <th className="py-1.5 px-2.5 text-right">Score</th>
                                      <th className="py-1.5 px-2.5">Type</th>
                                      <th className="py-1.5 px-2.5">Raw Audited Inputs</th>
                                      <th className="py-1.5 px-2.5">Formula / Basis</th>
                                    </tr>
                                  </thead>
                                  <tbody className="divide-y divide-[#27272A]">
                                    {n.score_breakdown.map((sb) => (
                                      <tr key={sb.key}>
                                        <td className="py-1.5 px-2.5 font-medium text-[#FAFAFA] whitespace-nowrap">{sb.criterion}</td>
                                        <td className="py-1.5 px-2.5 text-right font-mono text-[#FAFAFA]">{sb.score.toFixed(2)}</td>
                                        <td className="py-1.5 px-2.5">
                                          <ProvenanceBadge type={sb.provenance === "observed_formula" ? "calculated" : "estimate"} label={sb.provenance === "observed_formula" ? "Observed Formula" : "Analytical Prior"} />
                                        </td>
                                        <td className="py-1.5 px-2.5 font-mono text-[#A1A1AA]">{sb.inputs}</td>
                                        <td className="py-1.5 px-2.5 text-[#71717A]">{sb.formula}</td>
                                      </tr>
                                    ))}
                                  </tbody>
                                </table>
                              </div>
                            </div>
                          )}

                          {/* Row 3: Evidence Channels & Top Valid Videos */}
                          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 text-xs">
                            <div className="space-y-1.5">
                              <div className="font-semibold text-[#FAFAFA]">Top Audited Supporting Channels ({n.evidence_channels?.length || 0})</div>
                              {n.evidence_channels && n.evidence_channels.length > 0 ? (
                                <div className="space-y-1">
                                  {n.evidence_channels.map((ch) => (
                                    <a
                                      key={ch.channel_id}
                                      href={ch.channel_url}
                                      target="_blank"
                                      rel="noreferrer"
                                      onClick={(e) => e.stopPropagation()}
                                      className="flex items-center justify-between px-2.5 py-1.5 bg-[#111113] border border-[#27272A] rounded hover:border-blue-500 text-[11px]"
                                    >
                                      <span className="text-[#FAFAFA] font-medium truncate inline-flex items-center gap-1">
                                        {ch.channel_name} <ExternalLink className="w-3 h-3 text-[#71717A]" />
                                      </span>
                                      <span className="font-mono text-[#A1A1AA] shrink-0">
                                        {fmtNum(ch.subscriber_count)} subs · {fmtNum(ch.median_views)} med · {ch.strong_hits_20k} hits · {ch.repeatability_status.replace(/_/g, " ")}
                                      </span>
                                    </a>
                                  ))}
                                </div>
                              ) : (
                                <div className="text-[11px] text-rose-400">No valid niche channels retained after excluding noise.</div>
                              )}
                            </div>
                            <div className="space-y-1.5">
                              <div className="font-semibold text-[#FAFAFA]">Top Valid 90d Discovery Videos ({n.evidence_videos?.length || 0})</div>
                              {n.evidence_videos && n.evidence_videos.length > 0 ? (
                                <div className="space-y-1">
                                  {n.evidence_videos.map((v) => (
                                    <a
                                      key={v.video_id}
                                      href={v.url}
                                      target="_blank"
                                      rel="noreferrer"
                                      onClick={(e) => e.stopPropagation()}
                                      className="flex items-center justify-between gap-2 px-2.5 py-1.5 bg-[#111113] border border-[#27272A] rounded hover:border-blue-500 text-[11px]"
                                    >
                                      <span className="text-blue-400 truncate inline-flex items-center gap-1">
                                        {v.title} <ExternalLink className="w-3 h-3 shrink-0" />
                                      </span>
                                      <span className="font-mono text-[#A1A1AA] shrink-0">
                                        {fmtNum(v.view_count)} views ({fmtNum(v.subscriber_count)} subs)
                                      </span>
                                    </a>
                                  ))}
                                </div>
                              ) : (
                                <div className="text-[11px] text-[#71717A]">No valid 90d videos in niche.</div>
                              )}
                            </div>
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
