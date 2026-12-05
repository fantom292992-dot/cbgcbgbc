"use client";

import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { CheckCircle2, Clock, DollarSign } from "lucide-react";
import { ProvenanceBadge } from "./ProvenanceBadge";

interface ProdModel {
  niche_slug: string;
  niche_name: string;
  stages_hours: {
    research: number;
    scripting: number;
    voice_recording: number;
    visual_production: number;
    editing: number;
    thumbnail: number;
    revisions_qc: number;
    publishing: number;
  };
  total_hours_per_video: number;
  weekly_output_capacity: string;
  estimated_cost_per_video_usd: number;
  cost_breakdown: string;
  best_tools: string[];
  free_alternatives: string[];
  automation_potential: string;
  human_creative_core: string;
  technical_difficulty: string;
  bottlenecks: string[];
  scalability_rating: string;
  fits_budget_and_time: boolean;
}

export function ProductionClient({ models }: { models: ProdModel[] }) {
  const chartData = models.map((m) => ({
    name: m.niche_slug.replace(/-/g, " ").slice(0, 18),
    Research: m.stages_hours.research,
    Scripting: m.stages_hours.scripting,
    Voice: m.stages_hours.voice_recording,
    Visuals: m.stages_hours.visual_production,
    Editing: m.stages_hours.editing,
    Thumb: m.stages_hours.thumbnail,
    RevisionsQC: m.stages_hours.revisions_qc,
    Publish: m.stages_hours.publishing,
  }));

  return (
    <div className="space-y-5">
      {/* Creator Capacity Baseline */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <div className="bg-[#111113] border border-[#27272A] rounded p-3.5">
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
            <Clock className="w-3.5 h-3.5 text-blue-400" /> Audited Production Capacity
          </div>
          <div className="mt-1 text-lg font-mono font-semibold tabular-nums text-[#FAFAFA]">21–28 hrs / week</div>
          <div className="text-[11px] text-[#71717A]">Includes all 8 stages: Research → Publishing (1.5–2.0 LF/wk on core)</div>
        </div>
        <div className="bg-[#111113] border border-[#27272A] rounded p-3.5">
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
            <DollarSign className="w-3.5 h-3.5 text-blue-400" /> Per-Video Budget Ceiling
          </div>
          <div className="mt-1 text-lg font-mono font-semibold tabular-nums text-[#FAFAFA]">&lt;= $25.00 / video</div>
          <div className="text-[11px] text-[#71717A]">Survival/Paleo/Monte Carlo run $3–$10/vid; Animated Storytelling hits $24/$25</div>
        </div>
        <div className="bg-[#111113] border border-[#27272A] rounded p-3.5">
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Core Unfair Advantage
          </div>
          <div className="mt-1 text-sm font-semibold text-[#FAFAFA]">Blender + Three.js + Remotion + Own Voice</div>
          <div className="text-[11px] text-[#71717A]">Eliminates $500+ outsourced animation cost &amp; YPP reused-content risk</div>
        </div>
      </div>

      {/* Stacked Stage Hours Chart */}
      <div className="bg-[#111113] border border-[#27272A] rounded p-4">
        <div className="flex items-center justify-between mb-3">
          <div>
            <h2 className="text-sm font-semibold text-[#FAFAFA]">8-Stage Production Hours per Long-Form Episode</h2>
            <p className="text-[11px] text-[#71717A]">Accounts for revisions, QC, and publishing overhead alongside Blender/Remotion visuals</p>
          </div>
          <ProvenanceBadge type="estimate" />
        </div>
        <div className="h-[270px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 8, right: 16, left: -12, bottom: 24 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272A" vertical={false} />
              <XAxis dataKey="name" tick={{ fontSize: 10, fill: "#A1A1AA" }} stroke="#27272A" angle={-15} textAnchor="end" interval={0} />
              <YAxis tick={{ fontSize: 11, fill: "#A1A1AA" }} stroke="#27272A" unit="h" />
              <Tooltip contentStyle={{ fontSize: 12, backgroundColor: "#111113", borderColor: "#27272A", color: "#FAFAFA" }} />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              <Bar dataKey="Research" stackId="a" fill="#71717A" />
              <Bar dataKey="Scripting" stackId="a" fill="#52525B" />
              <Bar dataKey="Voice" stackId="a" fill="#10B981" />
              <Bar dataKey="Visuals" stackId="a" fill="#3B82F6" />
              <Bar dataKey="Editing" stackId="a" fill="#60A5FA" />
              <Bar dataKey="Thumb" stackId="a" fill="#F59E0B" />
              <Bar dataKey="RevisionsQC" stackId="a" fill="#F97316" name="Rev/QC" />
              <Bar dataKey="Publish" stackId="a" fill="#8B5CF6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Stage Time Table */}
      <div className="bg-[#111113] border border-[#27272A] rounded overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#18181B] border-b border-[#27272A] text-[10px] uppercase tracking-wider text-[#A1A1AA]">
                <th className="py-2.5 px-3">Niche</th>
                <th className="py-2.5 px-2 text-right">Res</th>
                <th className="py-2.5 px-2 text-right">Script</th>
                <th className="py-2.5 px-2 text-right">Voice</th>
                <th className="py-2.5 px-2 text-right">Visuals</th>
                <th className="py-2.5 px-2 text-right">Edit</th>
                <th className="py-2.5 px-2 text-right">Thumb</th>
                <th className="py-2.5 px-2 text-right">Rev/QC</th>
                <th className="py-2.5 px-2 text-right">Pub</th>
                <th className="py-2.5 px-3 text-right">Total</th>
                <th className="py-2.5 px-3 text-right">Cost</th>
                <th className="py-2.5 px-3">Sustained Capacity (21–28h/wk)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#27272A]">
              {models.map((m) => (
                <tr key={m.niche_slug} className="hover:bg-[#18181B]">
                  <td className="py-2.5 px-3 font-medium text-[#FAFAFA]">
                    <div>{m.niche_name}</div>
                    <div className="text-[11px] text-[#71717A]">{m.technical_difficulty} · Scale {m.scalability_rating}</div>
                  </td>
                  <td className="py-2.5 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{m.stages_hours.research}h</td>
                  <td className="py-2.5 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{m.stages_hours.scripting}h</td>
                  <td className="py-2.5 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{m.stages_hours.voice_recording}h</td>
                  <td className="py-2.5 px-2 text-right font-mono font-medium tabular-nums text-blue-400">{m.stages_hours.visual_production}h</td>
                  <td className="py-2.5 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{m.stages_hours.editing}h</td>
                  <td className="py-2.5 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{m.stages_hours.thumbnail}h</td>
                  <td className="py-2.5 px-2 text-right font-mono tabular-nums text-amber-400">{m.stages_hours.revisions_qc}h</td>
                  <td className="py-2.5 px-2 text-right font-mono tabular-nums text-[#A1A1AA]">{m.stages_hours.publishing}h</td>
                  <td className="py-2.5 px-3 text-right font-mono font-semibold tabular-nums text-[#FAFAFA]">{m.total_hours_per_video}h</td>
                  <td className="py-2.5 px-3 text-right font-mono tabular-nums text-[#FAFAFA]">${m.estimated_cost_per_video_usd.toFixed(0)}</td>
                  <td className="py-2.5 px-3 text-[#A1A1AA]">{m.weekly_output_capacity}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Toolkits, Automation & Bottlenecks */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {models.map((m) => (
          <div key={m.niche_slug} className="bg-[#111113] border border-[#27272A] rounded p-4 space-y-2 text-xs">
            <div className="flex items-center justify-between border-b border-[#27272A] pb-2">
              <span className="font-semibold text-[#FAFAFA]">{m.niche_name}</span>
              <span className="font-mono text-[11px] text-emerald-400 bg-emerald-500/10 border border-emerald-500/30 px-1.5 py-0.5 rounded">
                ${m.estimated_cost_per_video_usd}/vid · {m.total_hours_per_video}h
              </span>
            </div>
            <div className="text-[#FAFAFA]"><strong>Stack:</strong> <span className="text-[#A1A1AA]">{m.best_tools.join(" · ")}</span></div>
            <div className="text-[#A1A1AA]"><strong className="text-[#FAFAFA]">Free Alternatives:</strong> {m.free_alternatives.join(" · ")}</div>
            <div className="text-[#A1A1AA]"><strong className="text-[#FAFAFA]">Automation Leverage:</strong> {m.automation_potential}</div>
            <div className="text-[#A1A1AA]"><strong className="text-[#FAFAFA]">Bottleneck:</strong> {m.bottlenecks.join("; ")}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
