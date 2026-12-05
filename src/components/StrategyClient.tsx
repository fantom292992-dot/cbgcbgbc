"use client";

import React from "react";
import { AlertTriangle, Calendar, CheckCircle2, ExternalLink, Scale, ShieldAlert, Target } from "lucide-react";

interface RecBlock {
  niche_slug: string;
  title: string;
  why_it_won: string;
  supporting_channels: Array<{ name: string; subs: number; median_views: number; url: string }>;
  supporting_videos: Array<{ title: string; views: number; url: string }>;
  production_strategy: string;
  new_creator_accessibility: string;
  failure_modes: string[];
  invalidation_criteria?: string[];
}

interface StrategyData {
  audit_impact_note?: string;
  five_niche_comparison?: Array<{
    niche_slug: string;
    name: string;
    audited_rank: string;
    sensitivity_range: string;
    small_10k_rep: number;
    small_50k_rep: number;
    solo_hours_per_vid: number;
    cost_per_vid: number;
    est_lf_rpm: string;
    policy_risk: string;
    verdict: string;
  }>;
  executive_verdict: {
    A_best_overall: RecBlock;
    B_fastest_monetization: RecBlock;
    C_best_long_term_business: RecBlock;
    D_best_alternative: RecBlock;
  };
  single_vs_multi_channel_verdict: {
    verdict: string;
    reasoning: string;
  };
  controlled_testing_strategy: {
    test_batch_size: string;
    primary_kpis: string[];
    decision_gates: {
      continue_and_double_down: string;
      pivot_packaging_only: string;
      pivot_subniche: string;
    };
  };
  thirty_day_launch_plan: {
    channel_positioning: string;
    content_pillars: string[];
    first_video_concepts: Array<{ num: number; pillar: string; title: string; format: string; visual_hook: string }>;
    publishing_schedule: Array<{ week: string; focus: string; deliverables: string }>;
    thumbnail_rules: string[];
    title_rules: string[];
  };
  epistemic_ledger?: {
    verified_facts: string[];
    estimates: string[];
    assumptions: string[];
    unresolved_uncertainties: string[];
  };
}

interface SourceRow {
  id: number;
  title: string;
  url: string;
  category: string;
  verified_date: string;
  notes: string;
}

export function StrategyClient({ strategy, sources }: { strategy: StrategyData; sources: SourceRow[] }) {
  const recs: Array<{ badge: string; data: RecBlock; primary?: boolean }> = [
    { badge: "A · Best Balance (Effort / Opportunity / Repeatability)", data: strategy.executive_verdict.A_best_overall, primary: true },
    { badge: "B · Fastest Realistic Path to Full YPP", data: strategy.executive_verdict.B_fastest_monetization },
    { badge: "C · Best Long-Term Business & Revenue Potential", data: strategy.executive_verdict.C_best_long_term_business },
    { badge: "D · Best Code-Moat Alternative", data: strategy.executive_verdict.D_best_alternative },
  ];

  return (
    <div className="space-y-6">
      {strategy.audit_impact_note && (
        <div className="bg-blue-500/10 border border-blue-500/30 rounded p-4 text-xs text-[#E4E4E7] leading-relaxed">
          <div className="font-semibold text-blue-400 mb-1">Final Research Audit & Strategy Validation Note</div>
          {strategy.audit_impact_note}
        </div>
      )}

      {/* 5-Niche Audited Head-to-Head Comparison */}
      {strategy.five_niche_comparison && (
        <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
          <div className="px-4 py-3 border-b border-[#27272A] flex items-center gap-2">
            <Scale className="w-4 h-4 text-blue-400" />
            <h2 className="text-sm font-semibold text-[#FAFAFA]">Audited 5-Niche Head-to-Head Re-Comparison</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                  <th className="py-2.5 px-3">Niche</th>
                  <th className="py-2.5 px-3">Audited Rank</th>
                  <th className="py-2.5 px-3">Sensitivity</th>
                  <th className="py-2.5 px-2.5 text-right">&lt;10K / &lt;=50K Rep</th>
                  <th className="py-2.5 px-2.5 text-right">Hours / Cost</th>
                  <th className="py-2.5 px-3">Uncertain RPM</th>
                  <th className="py-2.5 px-3">Strategic Verdict</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#27272A]">
                {strategy.five_niche_comparison.map((row) => (
                  <tr key={row.niche_slug} className="hover:bg-[#18181B]">
                    <td className="py-2.5 px-3 font-semibold text-[#FAFAFA]">{row.name}</td>
                    <td className="py-2.5 px-3 font-mono text-[#FAFAFA]">{row.audited_rank}</td>
                    <td className="py-2.5 px-3 font-mono text-[#A1A1AA]">{row.sensitivity_range}</td>
                    <td className="py-2.5 px-2.5 text-right font-mono text-[#FAFAFA]">{row.small_10k_rep} / {row.small_50k_rep}</td>
                    <td className="py-2.5 px-2.5 text-right font-mono text-[#A1A1AA]">{row.solo_hours_per_vid}h · ${row.cost_per_vid}</td>
                    <td className="py-2.5 px-3 text-[#A1A1AA]">{row.est_lf_rpm}</td>
                    <td className="py-2.5 px-3 text-blue-300 font-medium">{row.verdict}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* A / B / C / D Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {recs.map(({ badge, data, primary }) => (
          <div
            key={badge}
            className={`bg-[#111113] rounded p-4 space-y-3 border ${
              primary ? "border-blue-500/60 ring-1 ring-blue-500/20" : "border-[#27272A]"
            }`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className={`px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wider rounded ${primary ? "bg-blue-600 text-white" : "bg-[#18181B] text-[#FAFAFA] border border-[#27272A]"}`}>
                {badge}
              </span>
              <span className="font-mono text-[11px] text-[#71717A]">{data.niche_slug}</span>
            </div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">{data.title}</h2>
            <p className="text-xs text-[#A1A1AA] leading-relaxed">{data.why_it_won}</p>

            <div className="space-y-1.5 text-xs pt-2 border-t border-[#27272A]">
              <div className="font-semibold text-[#FAFAFA]">Audited Supporting Channels & Videos:</div>
              <div className="flex flex-wrap gap-1.5">
                {data.supporting_channels.map((ch) => (
                  <a
                    key={ch.name}
                    href={ch.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 px-2 py-1 text-[11px] bg-[#18181B] border border-[#27272A] text-[#FAFAFA] rounded hover:border-blue-500"
                  >
                    <span>{ch.name} ({ch.subs.toLocaleString("en-US")} subs · {(ch.median_views / 1000).toFixed(1)}k med)</span>
                    <ExternalLink className="w-3 h-3 text-[#71717A]" />
                  </a>
                ))}
              </div>
              <ul className="space-y-1 pt-1">
                {data.supporting_videos.map((v) => (
                  <li key={v.url}>
                    <a href={v.url} target="_blank" rel="noreferrer" className="text-blue-400 hover:underline inline-flex items-center gap-1 text-[11px]">
                      <span>{v.title} ({v.views.toLocaleString("en-US")} views)</span>
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </li>
                ))}
              </ul>
            </div>

            <div className="grid grid-cols-1 gap-2 pt-2 border-t border-[#27272A] text-[11px] text-[#A1A1AA]">
              <div><strong className="text-[#FAFAFA]">Workflow:</strong> {data.production_strategy}</div>
              <div><strong className="text-[#FAFAFA]">Failure Modes:</strong> {data.failure_modes.join(" · ")}</div>
            </div>

            {data.invalidation_criteria && (
              <div className="p-2.5 bg-rose-500/10 border border-rose-500/30 rounded text-[11px] text-rose-200 space-y-1">
                <div className="font-semibold text-rose-300">What Would Invalidate This Recommendation:</div>
                <ul className="list-disc pl-4 space-y-0.5">
                  {data.invalidation_criteria.map((ic, i) => <li key={i}>{ic}</li>)}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Single vs Multi-Channel + Controlled Testing */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-2.5">
          <div className="flex items-center gap-2">
            <Target className="w-4 h-4 text-blue-400" />
            <h3 className="text-sm font-semibold text-[#FAFAFA]">Single-Channel vs Multi-Channel Verdict</h3>
          </div>
          <div className="text-xs font-semibold text-blue-400">{strategy.single_vs_multi_channel_verdict.verdict}</div>
          <p className="text-xs text-[#A1A1AA] leading-relaxed">{strategy.single_vs_multi_channel_verdict.reasoning}</p>
        </div>

        <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-2.5">
          <div className="flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-amber-400" />
            <h3 className="text-sm font-semibold text-[#FAFAFA]">Controlled Testing Gates ({strategy.controlled_testing_strategy.test_batch_size})</h3>
          </div>
          <div className="text-xs space-y-1.5 text-[#A1A1AA]">
            <div><strong className="text-emerald-400">Double Down:</strong> {strategy.controlled_testing_strategy.decision_gates.continue_and_double_down}</div>
            <div><strong className="text-blue-400">Fix Packaging Only:</strong> {strategy.controlled_testing_strategy.decision_gates.pivot_packaging_only}</div>
            <div><strong className="text-amber-400">Pivot Sub-Niche:</strong> {strategy.controlled_testing_strategy.decision_gates.pivot_subniche}</div>
          </div>
        </div>
      </div>

      {/* 30-Day Launch Plan */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-4">
        <div className="flex items-center gap-2 border-b border-[#27272A] pb-3">
          <Calendar className="w-4 h-4 text-blue-400" />
          <h2 className="text-sm font-semibold text-[#FAFAFA]">Realistic 30-Day Solo Launch Plan (6 Long-Form + 5 Linked Shorts inside 21–28h/week)</h2>
        </div>

        <div className="text-xs text-[#A1A1AA]">
          <strong className="text-[#FAFAFA]">Channel Positioning:</strong> {strategy.thirty_day_launch_plan.channel_positioning}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          {strategy.thirty_day_launch_plan.content_pillars.map((p) => (
            <div key={p} className="p-2.5 bg-[#18181B] border border-[#27272A] rounded font-medium text-[#FAFAFA]">
              {p}
            </div>
          ))}
        </div>

        {/* 6 First Video Concepts */}
        <div className="overflow-x-auto border border-[#27272A] rounded">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2 px-3">#</th>
                <th className="py-2 px-3">Pillar</th>
                <th className="py-2 px-3">Concept Title</th>
                <th className="py-2 px-3">Format</th>
                <th className="py-2 px-3">Visual & Packaging Hook</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {strategy.thirty_day_launch_plan.first_video_concepts.map((c) => (
                <tr key={c.num} className="hover:bg-[#18181B]">
                  <td className="py-2 px-3 font-mono text-[#A1A1AA]">{c.num}</td>
                  <td className="py-2 px-3 text-[#A1A1AA] whitespace-nowrap">{c.pillar.split("—")[0]}</td>
                  <td className="py-2 px-3 font-medium text-[#FAFAFA]">{c.title}</td>
                  <td className="py-2 px-3 font-mono text-[11px] whitespace-nowrap text-[#A1A1AA]">{c.format}</td>
                  <td className="py-2 px-3 text-[#A1A1AA]">{c.visual_hook}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Weekly Calendar + Rules */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 text-xs">
          <div className="space-y-2">
            <div className="font-semibold text-[#FAFAFA]">4-Week Execution Schedule</div>
            {strategy.thirty_day_launch_plan.publishing_schedule.map((w) => (
              <div key={w.week} className="p-2.5 bg-[#18181B] border border-[#27272A] rounded">
                <div className="font-semibold text-blue-400">{w.week} — {w.focus}</div>
                <div className="text-[#A1A1AA] mt-0.5">{w.deliverables}</div>
              </div>
            ))}
          </div>
          <div className="space-y-3">
            <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
              <div className="font-semibold text-[#FAFAFA] mb-1 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Thumbnail Rules
              </div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">
                {strategy.thirty_day_launch_plan.thumbnail_rules.map((r, i) => <li key={i}>{r}</li>)}
              </ul>
            </div>
            <div className="p-3 bg-[#18181B] border border-[#27272A] rounded">
              <div className="font-semibold text-[#FAFAFA] mb-1">Title Rules & KPI Targets</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">
                {strategy.thirty_day_launch_plan.title_rules.map((r, i) => <li key={i}>{r}</li>)}
                {strategy.controlled_testing_strategy.primary_kpis.map((k, i) => <li key={`k-${i}`}>{k}</li>)}
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* Epistemic Separation: Facts vs Estimates vs Assumptions vs Uncertainties */}
      {strategy.epistemic_ledger && (
        <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-3">
          <h3 className="text-sm font-semibold text-[#FAFAFA]">Verified Facts, Estimates, Assumptions & Unresolved Uncertainties</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-3 bg-[#18181B] border border-emerald-500/20 rounded space-y-1">
              <div className="font-semibold text-emerald-400">Verified Facts (Observed)</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">{strategy.epistemic_ledger.verified_facts.map((x, i) => <li key={i}>{x}</li>)}</ul>
            </div>
            <div className="p-3 bg-[#18181B] border border-amber-500/20 rounded space-y-1">
              <div className="font-semibold text-amber-400">Modeled Estimates</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">{strategy.epistemic_ledger.estimates.map((x, i) => <li key={i}>{x}</li>)}</ul>
            </div>
            <div className="p-3 bg-[#18181B] border border-blue-500/20 rounded space-y-1">
              <div className="font-semibold text-blue-400">Working Assumptions</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">{strategy.epistemic_ledger.assumptions.map((x, i) => <li key={i}>{x}</li>)}</ul>
            </div>
            <div className="p-3 bg-[#18181B] border border-rose-500/20 rounded space-y-1">
              <div className="font-semibold text-rose-400 flex items-center gap-1"><AlertTriangle className="w-3.5 h-3.5" /> Unresolved Uncertainties</div>
              <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">{strategy.epistemic_ledger.unresolved_uncertainties.map((x, i) => <li key={i}>{x}</li>)}</ul>
            </div>
          </div>
        </div>
      )}

      {/* Source Register */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-2">
        <h3 className="text-sm font-semibold text-[#FAFAFA]">Verified Primary Sources & Documentation</h3>
        <div className="divide-y divide-[#27272A] text-xs">
          {sources.map((s) => (
            <div key={s.id} className="py-2 flex flex-wrap items-center justify-between gap-2">
              <div>
                <a href={s.url} target="_blank" rel="noreferrer" className="font-medium text-blue-400 hover:underline inline-flex items-center gap-1">
                  {s.title} <ExternalLink className="w-3 h-3" />
                </a>
                <div className="text-[11px] text-[#A1A1AA]">{s.notes}</div>
              </div>
              <span className="font-mono text-[10px] text-[#71717A]">{s.category} · {s.verified_date}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
