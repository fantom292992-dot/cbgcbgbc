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
import { ChevronDown, ChevronRight, Download, Search } from "lucide-react";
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
  metrics: {
    english_videos: number;
    long_form_videos: number;
    shorts_videos: number;
    median_views: number;
    median_views_per_day: number;
    small_30d_breakouts: number;
    small_repeatable_channels: number;
    sampled_channels: number;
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
  risks: string[];
  shortlisted: boolean;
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

export function NichesClient({ niches }: { niches: NicheItem[] }) {
  const [query, setQuery] = useState("");
  const [rankMode, setRankMode] = useState<RankingMode>("overall");
  const [onlyShortlisted, setOnlyShortlisted] = useState(false);
  const [expanded, setExpanded] = useState<string | null>(niches[0]?.slug || null);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return niches
      .filter((n) => {
        if (onlyShortlisted && !n.shortlisted) return false;
        if (q && !n.name.toLowerCase().includes(q) && !n.category.toLowerCase().includes(q) && !n.slug.includes(q)) return false;
        return true;
      })
      .sort((a, b) => a.ranks[rankMode] - b.ranks[rankMode]);
  }, [niches, query, rankMode, onlyShortlisted]);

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
          <div className="flex items-center gap-3">
            <label className="inline-flex items-center gap-1.5 text-xs text-[#A1A1AA] cursor-pointer">
              <input
                type="checkbox"
                checked={onlyShortlisted}
                onChange={(e) => setOnlyShortlisted(e.target.checked)}
                className="rounded border-[#27272A] bg-[#18181B]"
              />
              Top 5 Shortlisted Only
            </label>
            <a
              href="/api/export/csv?table=niches"
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs border border-[#27272A] bg-[#18181B] text-[#FAFAFA] rounded hover:bg-[#27272A]"
            >
              <Download className="w-3.5 h-3.5" /> Export Niches CSV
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

      {/* Scatter Plot */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4">
        <div className="flex items-center justify-between mb-2">
          <div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">
              Opportunity Matrix: New-Channel Traction vs Competition Ease (Bubble = Monetization Potential)
            </h2>
            <p className="text-[11px] text-[#71717A]">
              Top-right quadrant indicates strong small-channel (&lt;=50k) breakouts with lower saturation. Analytical assessment scores (1–10).
            </p>
          </div>
          <ProvenanceBadge type="estimate" />
        </div>
        <div className="h-[260px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 12, right: 20, bottom: 16, left: -10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
              <XAxis type="number" dataKey="competitionEase" name="Competition Ease" domain={[4, 10.5]} tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" label={{ value: "Competition Ease (Higher = Lower Saturation)", position: "insideBottom", offset: -8, fontSize: 11, fill: "#71717A" }} />
              <YAxis type="number" dataKey="opportunity" name="New Channel Opportunity" domain={[2, 10.5]} tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" />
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

      {/* Comparison Table */}
      <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2.5 px-3">Rank</th>
                <th className="py-2.5 px-3">Niche</th>
                <th className="py-2.5 px-2.5 text-right">Total</th>
                <th className="py-2.5 px-2.5 text-right">Dem</th>
                <th className="py-2.5 px-2.5 text-right">Grw</th>
                <th className="py-2.5 px-2.5 text-right">NewCh</th>
                <th className="py-2.5 px-2.5 text-right">Cmp</th>
                <th className="py-2.5 px-2.5 text-right">Mon</th>
                <th className="py-2.5 px-2.5 text-right">Prod</th>
                <th className="py-2.5 px-2.5 text-right">Rep</th>
                <th className="py-2.5 px-2.5 text-right">Safe</th>
                <th className="py-2.5 px-3 text-right">&lt;=50k Rep</th>
                <th className="py-2.5 px-3">Confidence</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {filtered.map((n) => {
                const isOpen = expanded === n.slug;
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
                      <td className="py-2.5 px-2.5 text-right font-mono font-semibold tabular-nums text-[#FAFAFA]">{n.weighted_total.toFixed(2)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.current_demand.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.growth_momentum.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.new_channel_opportunity.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.competition_ease.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.monetization_potential.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.production_feasibility.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.repeatability.toFixed(1)}</td>
                      <td className="py-2.5 px-2.5 text-right font-mono tabular-nums text-[#A1A1AA]">{n.scores.monetization_safety.toFixed(1)}</td>
                      <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#FAFAFA]">{n.metrics.small_repeatable_channels}/{n.metrics.sampled_channels}</td>
                      <td className="py-2.5 px-3 text-[11px] text-[#A1A1AA]">{n.confidence}</td>
                    </tr>
                    {isOpen && (
                      <tr className="bg-[#18181B]">
                        <td colSpan={13} className="p-4 border-t border-[#27272A]">
                          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
                            <div className="space-y-1.5">
                              <div className="font-semibold text-[#FAFAFA]">Observed Sample Telemetry</div>
                              <div className="font-mono text-[11px] text-[#A1A1AA] space-y-1">
                                <div>English Videos: {n.metrics.english_videos} (LF {n.metrics.long_form_videos} / SH {n.metrics.shorts_videos})</div>
                                <div>Median Views: {fmtNum(n.metrics.median_views)} | Median VPD: {fmtNum(n.metrics.median_views_per_day)}</div>
                                <div>30d Small Breakouts (&lt;=50k): {n.metrics.small_30d_breakouts}</div>
                                <div>RPM Tier: {n.rpm_tier}</div>
                              </div>
                            </div>
                            <div className="space-y-1.5">
                              <div className="flex items-center gap-2">
                                <span className="font-semibold text-[#FAFAFA]">vidIQ Search Companion</span>
                                <ProvenanceBadge type={n.vidiq_search ? "vidiq" : "unavailable"} />
                              </div>
                              {n.vidiq_search ? (
                                <div className="font-mono text-[11px] text-[#A1A1AA] space-y-1">
                                  <div>Query: &ldquo;{n.vidiq_search.query}&rdquo;</div>
                                  <div>Score: {n.vidiq_search.overall_score} ({n.vidiq_search.overall_rating}) | Vol: {n.vidiq_search.volume} | Comp: {n.vidiq_search.competition}</div>
                                  <div>Avg Views: {n.vidiq_search.avg_views} | Avg Subs: {n.vidiq_search.avg_subs} | 7d: {n.vidiq_search.last_7_days}</div>
                                </div>
                              ) : (
                                <div className="text-[11px] text-[#71717A]">Not sampled in 13-query vidIQ Search Companion audit.</div>
                              )}
                            </div>
                            <div className="space-y-1.5">
                              <div className="font-semibold text-[#FAFAFA]">Key Risks & Constraints</div>
                              <ul className="list-disc pl-4 text-[11px] text-[#A1A1AA] space-y-1">
                                {n.risks.map((r, i) => (
                                  <li key={i}>{r}</li>
                                ))}
                              </ul>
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
