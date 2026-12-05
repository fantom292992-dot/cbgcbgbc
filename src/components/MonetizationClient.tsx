"use client";

import React, { useState } from "react";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { AlertTriangle, ExternalLink, ShieldAlert, ShieldCheck } from "lucide-react";
import { ProvenanceBadge } from "./ProvenanceBadge";

interface ScenarioResult {
  assumptions: string;
  tier1_month: number | null;
  tier2_month: number | null;
  watch_4k_month?: number | null;
  subs_1k_month?: number | null;
  binding_bottleneck?: string;
  trajectory: Array<{ month: number; cumulative_watch_hours: number; cumulative_subs: number }>;
}

interface MonetizationNiche {
  niche_slug: string;
  niche_name: string;
  primary_format: string;
  rpm_estimates_usd: {
    long_form_conservative: number;
    long_form_moderate: number;
    long_form_optimistic: number;
    shorts_moderate: number;
    source_basis?: string;
  };
  revenue_scenarios_at_scale: {
    conservative_monthly_usd: number;
    moderate_monthly_usd: number;
    optimistic_monthly_usd: number;
    assumptions: string;
  };
  safety_score: number;
  safety_factors: Record<string, string>;
  safety_remediation: string[];
  ypp_scenarios: {
    format_modeled: string;
    pessimistic: ScenarioResult;
    realistic: ScenarioResult;
    optimistic: ScenarioResult;
  };
}

export function MonetizationClient({
  policies,
  shortsComparison,
  niches,
}: {
  policies: Record<string, unknown>;
  shortsComparison: { summary: string; policy_disclaimer?: string };
  niches: MonetizationNiche[];
}) {
  const [selectedSlug, setSelectedSlug] = useState(niches[0]?.niche_slug || "");
  const active = niches.find((n) => n.niche_slug === selectedSlug) || niches[0];

  const rpmChartData = niches.map((n) => ({
    name: n.niche_slug.replace(/-/g, " ").slice(0, 18),
    Conservative: n.rpm_estimates_usd.long_form_conservative,
    Moderate: n.rpm_estimates_usd.long_form_moderate,
    Optimistic: n.rpm_estimates_usd.long_form_optimistic,
  }));

  const yppChartData = active
    ? active.ypp_scenarios.realistic.trajectory.map((pt, idx) => ({
        month: `M${pt.month}`,
        Optimistic: active.ypp_scenarios.optimistic.trajectory[idx]?.cumulative_watch_hours || 0,
        Realistic: pt.cumulative_watch_hours,
        Pessimistic: active.ypp_scenarios.pessimistic.trajectory[idx]?.cumulative_watch_hours || 0,
        Threshold: 4000,
      }))
    : [];

  const yppTiers = (policies as { ypp_tiers?: Record<string, { name: string; subscribers: number; watch_hours_365d: number; or_shorts_views_90d: number; includes_ad_revenue: boolean; source_url: string }> }).ypp_tiers;
  const keyPolicies = (policies as { key_policies?: Record<string, { summary: string; source_url: string }> }).key_policies;

  return (
    <div className="space-y-5">
      {/* Non-Guarantee & Uncertain Estimate Banner */}
      <div className="bg-amber-500/10 border border-amber-500/30 rounded p-3.5 text-xs text-amber-200 flex items-start gap-2.5">
        <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <div className="font-semibold text-amber-300">Audit Disclosure: Uncertain RPM Estimates &amp; No YPP Guarantees</div>
          <p className="text-[#E4E4E7] leading-relaxed">
            {shortsComparison.policy_disclaimer || "No YPP timeline is guaranteed and no format is automatically approved—every channel undergoes manual policy review. Real creator RPMs are private Studio metrics."}
          </p>
        </div>
      </div>

      {/* Official YPP Rules & Under-18 AdSense */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">Verified Official YPP Requirements & Policy Matrix (Dec 2026)</h2>
            <p className="text-[11px] text-[#71717A]">Verified directly against support.google.com documentation</p>
          </div>
          <ProvenanceBadge type="observed" label="Official Docs" />
        </div>

        {yppTiers && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
            {Object.values(yppTiers).map((t) => (
              <div key={t.name} className="p-3 bg-[#18181B] border border-[#27272A] rounded space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-[#FAFAFA]">{t.name}</span>
                  <a href={t.source_url} target="_blank" rel="noreferrer" className="text-blue-400 hover:underline inline-flex items-center gap-0.5 text-[11px]">
                    Source <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
                <div className="font-mono text-[11px] text-[#A1A1AA]">
                  Subs: <strong className="text-[#FAFAFA]">{t.subscribers.toLocaleString("en-US")}</strong> · Long-Form: <strong className="text-[#FAFAFA]">{t.watch_hours_365d.toLocaleString("en-US")} hrs / 365d</strong> OR Shorts: <strong className="text-[#FAFAFA]">{(t.or_shorts_views_90d / 1_000_000).toFixed(0)}M rolling 90d views</strong>
                </div>
                <div className="text-[11px] text-[#A1A1AA]">
                  Ad Revenue Sharing: <strong className="text-[#FAFAFA]">{t.includes_ad_revenue ? "YES (55% Watch Page / 45% Shorts Pool)" : "NO (Fan Funding & Shopping only)"}</strong>
                </div>
              </div>
            ))}
          </div>
        )}

        {keyPolicies && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
            {Object.entries(keyPolicies).map(([k, val]) => (
              <div key={k} className="p-3 bg-[#18181B] border border-[#27272A] rounded space-y-1">
                <div className="flex items-center justify-between gap-1">
                  <span className="font-semibold text-[#FAFAFA] capitalize">{k.replace(/_/g, " ")}</span>
                  <a href={val.source_url} target="_blank" rel="noreferrer" className="text-blue-400 hover:underline">
                    <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
                <p className="text-[11px] text-[#A1A1AA] leading-relaxed">{val.summary}</p>
              </div>
            ))}
          </div>
        )}

        <div className="p-3 bg-blue-500/10 border border-blue-500/30 rounded text-xs text-[#E4E4E7]">
          <strong className="text-blue-400">Calibrated YPP Bottleneck Math:</strong> {shortsComparison.summary}
        </div>
      </div>

      {/* RPM Scenarios Chart */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4">
        <div className="flex items-center justify-between mb-3">
          <div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">Tier-1 Long-Form RPM Scenarios (Uncertain Industry Estimates, USD)</h2>
            <p className="text-[11px] text-[#71717A]">Bounded from secondary creator benchmarks (AIR Media-Tech); private YouTube Studio RPMs are unobservable externally.</p>
          </div>
          <ProvenanceBadge type="estimate" label="Uncertain Estimate" />
        </div>
        <div className="h-[260px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rpmChartData} margin={{ top: 8, right: 16, left: -10, bottom: 24 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272A" vertical={false} />
              <XAxis dataKey="name" tick={{ fontSize: 10, fill: "#A1A1AA" }} stroke="#27272A" angle={-15} textAnchor="end" interval={0} />
              <YAxis tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" unit="$" />
              <Tooltip contentStyle={{ fontSize: 12, backgroundColor: "#111113", borderColor: "#27272A", color: "#FAFAFA" }} />
              <Legend wrapperStyle={{ fontSize: 11, color: "#A1A1AA" }} />
              <Bar dataKey="Conservative" fill="#71717A" />
              <Bar dataKey="Moderate" fill="#3B82F6" />
              <Bar dataKey="Optimistic" fill="#10B981" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Interactive Niche Selector: Time-to-YPP & 10-Factor Safety */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-semibold text-[#FAFAFA]">Calibrated Time-to-YPP Trajectory & 10-Factor Policy Audit</h2>
          <div className="flex flex-wrap gap-1.5">
            {niches.map((n) => (
              <button
                key={n.niche_slug}
                onClick={() => setSelectedSlug(n.niche_slug)}
                className={`px-2.5 py-1 text-xs rounded border ${
                  selectedSlug === n.niche_slug
                    ? "bg-blue-600 text-white border-blue-500"
                    : "bg-[#18181B] text-[#A1A1AA] border-[#27272A] hover:bg-[#27272A] hover:text-[#FAFAFA]"
                }`}
              >
                {n.niche_slug.replace(/-/g, " ")}
              </button>
            ))}
          </div>
        </div>

        {active && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-[#FAFAFA]">
                  12-Month Watch Hours vs 4,000h Gate ({active.ypp_scenarios.format_modeled})
                </span>
                <ProvenanceBadge type="estimate" />
              </div>
              <div className="h-[240px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={yppChartData} margin={{ top: 8, right: 12, left: 0, bottom: 8 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
                    <XAxis dataKey="month" tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" />
                    <YAxis tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" />
                    <Tooltip contentStyle={{ fontSize: 12, backgroundColor: "#111113", borderColor: "#27272A", color: "#FAFAFA" }} />
                    <Legend wrapperStyle={{ fontSize: 11 }} />
                    <Line type="monotone" dataKey="Optimistic" stroke="#10B981" strokeWidth={2} dot={false} />
                    <Line type="monotone" dataKey="Realistic" stroke="#3B82F6" strokeWidth={2.5} />
                    <Line type="monotone" dataKey="Pessimistic" stroke="#71717A" strokeWidth={2} dot={false} />
                    <Line type="monotone" dataKey="Threshold" stroke="#EF4444" strokeDasharray="4 4" dot={false} name="4,000h Gate" />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              <div className="grid grid-cols-3 gap-2 text-[11px]">
                <div className="p-2 bg-[#18181B] border border-[#27272A] rounded space-y-0.5">
                  <div className="font-semibold text-emerald-400">Optimistic</div>
                  <div className="font-mono text-[#FAFAFA]">Full YPP: M{active.ypp_scenarios.optimistic.tier2_month ?? ">12"}</div>
                  <div className="font-mono text-[10px] text-[#71717A]">
                    4k hrs: M{active.ypp_scenarios.optimistic.watch_4k_month ?? ">12"} · 1k subs: M{active.ypp_scenarios.optimistic.subs_1k_month ?? ">12"}
                  </div>
                  <div className="text-[#71717A]">{active.ypp_scenarios.optimistic.assumptions}</div>
                </div>
                <div className="p-2 bg-blue-500/10 border border-blue-500/30 rounded space-y-0.5">
                  <div className="font-semibold text-blue-400">Realistic</div>
                  <div className="font-mono text-[#FAFAFA]">Full YPP: M{active.ypp_scenarios.realistic.tier2_month ?? ">12"}</div>
                  <div className="font-mono text-[10px] text-blue-300">
                    4k hrs: M{active.ypp_scenarios.realistic.watch_4k_month ?? ">12"} · 1k subs: M{active.ypp_scenarios.realistic.subs_1k_month ?? ">12"}
                  </div>
                  <div className="text-[#A1A1AA]">{active.ypp_scenarios.realistic.assumptions}</div>
                </div>
                <div className="p-2 bg-[#18181B] border border-[#27272A] rounded space-y-0.5">
                  <div className="font-semibold text-[#A1A1AA]">Pessimistic</div>
                  <div className="font-mono text-[#FAFAFA]">Full YPP: M{active.ypp_scenarios.pessimistic.tier2_month ?? ">12"}</div>
                  <div className="font-mono text-[10px] text-[#71717A]">
                    4k hrs: M{active.ypp_scenarios.pessimistic.watch_4k_month ?? ">12"} · 1k subs: M{active.ypp_scenarios.pessimistic.subs_1k_month ?? ">12"}
                  </div>
                  <div className="text-[#71717A]">{active.ypp_scenarios.pessimistic.assumptions}</div>
                </div>
              </div>
              {active.ypp_scenarios.realistic.binding_bottleneck && (
                <div className="text-[11px] font-mono text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded px-2.5 py-1.5">
                  Binding YPP Gate (Realistic): {active.ypp_scenarios.realistic.binding_bottleneck}
                </div>
              )}
            </div>

            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-1.5">
                  {active.safety_score >= 8 ? <ShieldCheck className="w-4 h-4 text-emerald-400" /> : <ShieldAlert className="w-4 h-4 text-amber-400" />}
                  <span className="text-xs font-semibold text-[#FAFAFA]">
                    Policy Safety Score: {active.safety_score.toFixed(1)} / 10
                  </span>
                </div>
                <span className="text-[11px] font-mono text-[#A1A1AA]">
                  Uncertain Mod @ Scale: ${active.revenue_scenarios_at_scale.moderate_monthly_usd.toLocaleString("en-US")}/mo
                </span>
              </div>
              {active.rpm_estimates_usd.source_basis && (
                <div className="text-[11px] text-[#71717A] bg-[#18181B] border border-[#27272A] rounded p-2">
                  {active.rpm_estimates_usd.source_basis}
                </div>
              )}
              <div className="border border-[#27272A] rounded divide-y divide-[#27272A] text-xs bg-[#18181B]">
                {Object.entries(active.safety_factors).map(([k, val]) => (
                  <div key={k} className="px-3 py-1.5 flex justify-between gap-4">
                    <span className="font-medium text-[#A1A1AA] capitalize">{k.replace(/_/g, " ")}</span>
                    <span className="text-right text-[#FAFAFA]">{val}</span>
                  </div>
                ))}
              </div>
              <div className="p-2.5 bg-[#18181B] border border-[#27272A] rounded text-xs">
                <div className="font-semibold text-[#FAFAFA] mb-1">Safety Remediation Rules:</div>
                <ul className="list-disc pl-4 text-[#A1A1AA] space-y-1">
                  {active.safety_remediation.map((r, i) => <li key={i}>{r}</li>)}
                </ul>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
