"use client";

import React, { useMemo, useState } from "react";
import { AlertTriangle, ExternalLink, Layers, Sparkles } from "lucide-react";
import { fmtDuration, fmtNum } from "@/lib/format";
import { ProvenanceBadge } from "./ProvenanceBadge";

export interface DeepAnalysisItem {
  video_id: string;
  niche_slug: string;
  title: string;
  url: string;
  channel_name: string;
  format: string;
  duration_sec: number | null;
  view_count: number | null;
  subscriber_count: number | null;
  views_to_subs_ratio: number | null;
  vidiq_vph: string | number | null;
  vidiq_outlier_score: string | null;
  vidiq_engagement_pct: string | null;
  vidiq_seo_score: string | null;
  is_flagship: boolean;
  is_metadata_visual_only?: boolean;
  analysis_depth_label?: string;
  niche_audit_flag?: string | null;
  inspection_method: string;
  transcript_status: string;
  word_count: number | null;
  words_per_minute: number | null;
  local_thumbnail: string;
  local_keyframe_sheet: string | null;
  thumbnail_analysis: {
    visual_description: string;
    composition_and_hierarchy: string;
    title_synergy: string;
  };
  title_analysis: {
    length_chars: number;
    structure_formula: string;
    emotional_triggers: string[];
    promise_alignment: string;
  };
  hook_analysis: Record<string, string>;
  script_and_storytelling: {
    word_count: number | null;
    words_per_minute: number | null;
    narrative_arc: string;
    opening_excerpt: string;
  };
  visual_production: {
    primary_medium: string;
    cut_frequency: string;
    storyboard_covered_sec: number | null;
  };
  timestamped_breakdown: Array<{
    ts: string;
    visual: string;
    narration_quote?: string;
    purpose: string;
  }>;
  audio_analysis: {
    words_per_minute: number | null;
    pacing_assessment: string;
    verification_note: string;
  };
  repeatability_blueprint: {
    essential: string[];
    optional: string[];
    automatable: string[];
    human_core: string[];
    effort_hours: string;
    weekly_capacity: string;
  };
}

const NICHE_LABELS: Record<string, string> = {
  "extreme-survival-scenarios": "1. Extreme Survival (#1)",
  "prehistoric-paleo-3d": "2. Prehistoric & Paleo 3D (#2)",
  "history-visual-docs": "3. History Visual Docs (#3)",
  "monte-carlo-simulations": "4. Monte Carlo Sims (#4)",
  "internet-culture-docs": "5. Internet Culture (#6)",
  "animated-storytelling": "Animated Storytelling (#9 Post-Audit)",
  "3d-engineering-explainers": "3D Engineering (#1 LT Rev)",
};

export function AnalysisClient({ analyses }: { analyses: DeepAnalysisItem[] }) {
  const nicheSlugs = Object.keys(NICHE_LABELS).filter((s) => analyses.some((a) => a.niche_slug === s));
  const [activeNiche, setActiveNiche] = useState(nicheSlugs[0] || "extreme-survival-scenarios");
  const [depthFilter, setDepthFilter] = useState<"all" | "transcript" | "visual_only">("all");

  const nicheVideos = useMemo(
    () =>
      analyses.filter((a) => {
        if (a.niche_slug !== activeNiche) return false;
        if (depthFilter === "transcript" && a.transcript_status !== "available") return false;
        if (depthFilter === "visual_only" && a.transcript_status === "available") return false;
        return true;
      }),
    [analyses, activeNiche, depthFilter]
  );
  const [selectedId, setSelectedId] = useState<string>(nicheVideos[0]?.video_id || "");

  const current = useMemo(
    () => nicheVideos.find((v) => v.video_id === selectedId) || nicheVideos[0],
    [nicheVideos, selectedId]
  );

  const totalWithTranscript = analyses.filter((a) => a.transcript_status === "available").length;
  const totalVisualOnly = analyses.length - totalWithTranscript;

  return (
    <div className="space-y-4">
      {/* Niche Selector & Transcript Depth Filter */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-3 space-y-2.5">
        <div className="flex flex-wrap gap-1.5">
          {nicheSlugs.map((slug) => (
            <button
              key={slug}
              onClick={() => {
                setActiveNiche(slug);
                const first = analyses.find((a) => a.niche_slug === slug);
                if (first) setSelectedId(first.video_id);
              }}
              className={`px-3 py-1.5 text-xs font-medium rounded border transition-colors ${
                activeNiche === slug
                  ? "bg-blue-600 text-white border-blue-500"
                  : "bg-[#18181B] text-[#A1A1AA] border-[#27272A] hover:bg-[#27272A] hover:text-[#FAFAFA]"
              }`}
            >
              {NICHE_LABELS[slug]}
            </button>
          ))}
        </div>
        <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-[#27272A] text-xs">
          <div className="flex flex-wrap gap-1.5">
            {[
              { key: "all", label: `All (${analyses.length})` },
              { key: "transcript", label: `With Transcript (${totalWithTranscript})` },
              { key: "visual_only", label: `Metadata & Visual Only — No Transcript (${totalVisualOnly})` },
            ].map((f) => (
              <button
                key={f.key}
                onClick={() => setDepthFilter(f.key as typeof depthFilter)}
                className={`px-2.5 py-1 text-[11px] rounded border ${
                  depthFilter === f.key
                    ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
                    : "bg-[#18181B] text-[#A1A1AA] border-[#27272A] hover:text-[#FAFAFA]"
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>
          <span className="text-[11px] text-[#71717A]">
            Showing {nicheVideos.length} videos in active niche
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Left Video List */}
        <div className="lg:col-span-4 bg-[#111113] border border-[#27272A] rounded overflow-hidden self-start">
          <div className="px-3.5 py-2.5 border-b border-[#27272A] bg-[#18181B] text-xs font-semibold text-[#FAFAFA]">
            Analyzed Videos ({nicheVideos.length})
          </div>
          <div className="divide-y divide-[#27272A] max-h-[760px] overflow-y-auto">
            {nicheVideos.length === 0 ? (
              <div className="p-6 text-xs text-center text-[#71717A]">No videos match the selected depth filter in this niche.</div>
            ) : (
              nicheVideos.map((v) => {
                const active = current?.video_id === v.video_id;
                const noTr = v.transcript_status !== "available";
                return (
                  <button
                    key={v.video_id}
                    onClick={() => setSelectedId(v.video_id)}
                    className={`w-full text-left p-3 flex items-start gap-2.5 transition-colors ${
                      active ? "bg-blue-500/10" : "hover:bg-[#18181B]"
                    }`}
                  >
                    <img
                      src={v.local_thumbnail}
                      alt=""
                      className="w-20 h-11 object-cover rounded border border-[#27272A] shrink-0"
                    />
                    <div className="min-w-0">
                      <div className="text-xs font-medium text-[#FAFAFA] line-clamp-2">{v.title}</div>
                      <div className="text-[11px] text-[#A1A1AA] mt-1 font-mono tabular-nums">
                        {v.channel_name} · {fmtNum(v.view_count)}
                      </div>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {v.is_flagship && (
                          <span className="px-1.5 py-0.5 text-[9px] font-semibold uppercase bg-blue-500/10 text-blue-400 border border-blue-500/30 rounded">
                            Storyboard + vidIQ
                          </span>
                        )}
                        <span
                          className={`px-1.5 py-0.5 text-[9px] uppercase border rounded ${
                            noTr
                              ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
                              : "bg-zinc-800 text-zinc-300 border-zinc-700"
                          }`}
                        >
                          {noTr ? "Metadata & Visual Only" : `${v.words_per_minute ?? "?"} WPM`}
                        </span>
                      </div>
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </div>

        {/* Right Detail Panel */}
        {current && (
          <div className="lg:col-span-8 space-y-4">
            {/* Header Card */}
            <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="space-y-1 max-w-2xl">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-[10px] font-mono uppercase px-1.5 py-0.5 bg-zinc-800 text-zinc-300 border border-zinc-700 rounded">
                      {current.format === "shorts" ? "Shorts" : "Long-Form"} · {fmtDuration(current.duration_sec)}
                    </span>
                    <span
                      className={`text-[10px] font-medium px-2 py-0.5 rounded border ${
                        current.transcript_status !== "available"
                          ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
                          : "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                      }`}
                    >
                      {current.analysis_depth_label || current.inspection_method}
                    </span>
                  </div>
                  <h2 className="text-base font-semibold text-[#FAFAFA]">{current.title}</h2>
                  <div className="text-xs text-[#A1A1AA] font-mono tabular-nums">
                    {current.channel_name} · Subs: {fmtNum(current.subscriber_count)} · Views: {fmtNum(current.view_count)}
                    {current.vidiq_vph ? ` · ${current.vidiq_vph} VPH` : ""}
                    {current.vidiq_outlier_score ? ` · ${current.vidiq_outlier_score} Outlier` : ""}
                  </div>
                </div>
                <a
                  href={current.url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-[#18181B] border border-[#27272A] text-[#FAFAFA] rounded hover:bg-[#27272A]"
                >
                  Open on YouTube <ExternalLink className="w-3.5 h-3.5" />
                </a>
              </div>

              {current.niche_audit_flag && (
                <div className="p-2.5 bg-amber-500/10 border border-amber-500/30 rounded text-[11px] text-amber-300 flex items-start gap-2">
                  <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                  <span><strong>Channel Audit Flag:</strong> {current.niche_audit_flag}</span>
                </div>
              )}

              {/* Visual Assets */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <div className="text-[11px] font-semibold uppercase tracking-wider text-[#71717A] mb-1.5">Thumbnail</div>
                  <img
                    src={current.local_thumbnail}
                    alt={current.title}
                    className="w-full rounded border border-[#27272A]"
                  />
                </div>
                <div className="md:col-span-2 space-y-2 text-xs">
                  <div className="font-semibold text-[#FAFAFA]">Thumbnail & Title Breakdown</div>
                  <p className="text-[#A1A1AA] leading-relaxed"><strong className="text-[#FAFAFA]">Visual:</strong> {current.thumbnail_analysis.visual_description}</p>
                  <p className="text-[#A1A1AA] leading-relaxed"><strong className="text-[#FAFAFA]">Composition:</strong> {current.thumbnail_analysis.composition_and_hierarchy}</p>
                  <p className="text-[#A1A1AA] leading-relaxed">
                    <strong className="text-[#FAFAFA]">Title Formula ({current.title_analysis.length_chars} chars):</strong> {current.title_analysis.structure_formula} — {current.title_analysis.emotional_triggers.join(", ")}
                  </p>
                </div>
              </div>
            </div>

            {/* Flagship Storyboard Contact Sheet */}
            {current.local_keyframe_sheet && (
              <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Layers className="w-4 h-4 text-blue-400" />
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-[#FAFAFA]">
                      Observed Storyboard Contact Sheet (YouTube sb0 · First ~{current.visual_production.storyboard_covered_sec || "?"}s)
                    </h3>
                  </div>
                  <ProvenanceBadge type="observed" />
                </div>
                <img
                  src={current.local_keyframe_sheet}
                  alt="Storyboard sheet"
                  className="w-full rounded border border-[#27272A]"
                />
              </div>
            )}

            {/* Hook & Script Analysis */}
            <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-[#FAFAFA]">Hook & Opening Transcript (0–60s)</h3>
                <span className="text-[11px] font-mono text-[#A1A1AA]">
                  {current.transcript_status === "available"
                    ? `${current.word_count} words · ${current.words_per_minute} WPM`
                    : "Metadata & Visual Only — Captions Unavailable"}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs">
                {[
                  ["0–3s", current.hook_analysis["0_3s"]],
                  ["3–5s", current.hook_analysis["3_5s"]],
                  ["5–10s", current.hook_analysis["5_10s"]],
                  ["10–30s", current.hook_analysis["10_30s"]],
                  ["30–60s", current.hook_analysis["30_60s"]],
                ].map(([win, txt]) => (
                  <div key={win} className="p-2.5 bg-[#18181B] border border-[#27272A] rounded">
                    <div className="font-mono text-[10px] font-semibold text-blue-400">{win}</div>
                    <div className="mt-1 text-[#A1A1AA] leading-relaxed">{txt}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Timestamped Breakdown + Visual/Audio */}
            <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
              <h3 className="text-sm font-semibold text-[#FAFAFA]">Visual Production, Audio & Timestamped Breakdown</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                <div className="p-3 bg-[#18181B] border border-[#27272A] rounded space-y-1">
                  <div className="font-semibold text-[#FAFAFA]">Visual Language</div>
                  <p className="text-[#A1A1AA]">{current.visual_production.primary_medium}</p>
                  <p className="font-mono text-[11px] text-[#71717A]">Cut cadence: {current.visual_production.cut_frequency}</p>
                </div>
                <div className="p-3 bg-[#18181B] border border-[#27272A] rounded space-y-1">
                  <div className="font-semibold text-[#FAFAFA]">Audio & Pacing</div>
                  <p className="text-[#A1A1AA]">{current.audio_analysis.pacing_assessment}</p>
                  <p className="text-[11px] text-[#71717A]">{current.audio_analysis.verification_note}</p>
                </div>
              </div>

              {current.timestamped_breakdown.length > 0 && (
                <div className="overflow-x-auto border border-[#27272A] rounded">
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                        <th className="py-2 px-3">Timestamp</th>
                        <th className="py-2 px-3">Observed Visual / Quote</th>
                        <th className="py-2 px-3">Narrative Purpose</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#27272A]">
                      {current.timestamped_breakdown.map((row, idx) => (
                        <tr key={idx}>
                          <td className="py-2 px-3 font-mono whitespace-nowrap text-blue-400">{row.ts}</td>
                          <td className="py-2 px-3 text-[#FAFAFA]">
                            <div>{row.visual}</div>
                            {row.narration_quote && (
                              <div className="text-[11px] text-[#A1A1AA] italic mt-0.5">&ldquo;{row.narration_quote}&rdquo;</div>
                            )}
                          </td>
                          <td className="py-2 px-3 text-[#A1A1AA]">{row.purpose}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            {/* Repeatability Blueprint */}
            <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-blue-400" />
                  <h3 className="text-sm font-semibold text-[#FAFAFA]">Niche Repeatability Blueprint</h3>
                </div>
                <span className="font-mono text-[11px] text-[#A1A1AA]">
                  {current.repeatability_blueprint.effort_hours} · {current.repeatability_blueprint.weekly_capacity}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
                  <div className="font-semibold text-[#FAFAFA] mb-1">Essential Elements</div>
                  <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">
                    {current.repeatability_blueprint.essential.map((x, i) => <li key={i}>{x}</li>)}
                  </ul>
                </div>
                <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
                  <div className="font-semibold text-[#FAFAFA] mb-1">Automatable (Remotion / Blender / Three.js)</div>
                  <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">
                    {current.repeatability_blueprint.automatable.map((x, i) => <li key={i}>{x}</li>)}
                  </ul>
                </div>
                <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
                  <div className="font-semibold text-[#FAFAFA] mb-1">Human Creative Core</div>
                  <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">
                    {current.repeatability_blueprint.human_core.map((x, i) => <li key={i}>{x}</li>)}
                  </ul>
                </div>
                <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
                  <div className="font-semibold text-[#FAFAFA] mb-1">Optional / Avoid Over-Scoping</div>
                  <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">
                    {current.repeatability_blueprint.optional.map((x, i) => <li key={i}>{x}</li>)}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
