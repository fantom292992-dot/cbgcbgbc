import React from "react";

export type ProvenanceType = "observed" | "calculated" | "vidiq" | "estimate" | "unavailable";

const STYLES: Record<ProvenanceType, string> = {
  observed: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
  calculated: "bg-zinc-800 text-zinc-300 border-zinc-700",
  vidiq: "bg-blue-500/10 text-blue-400 border-blue-500/30",
  estimate: "bg-amber-500/10 text-amber-400 border-amber-500/30",
  unavailable: "bg-zinc-900 text-zinc-500 border-zinc-800",
};

const LABELS: Record<ProvenanceType, string> = {
  observed: "Observed",
  calculated: "Calculated",
  vidiq: "vidIQ",
  estimate: "Estimate",
  unavailable: "Unavailable",
};

export function ProvenanceBadge({ type, label }: { type: ProvenanceType; label?: string }) {
  return (
    <span
      className={`inline-flex items-center px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wider border rounded ${STYLES[type]}`}
    >
      {label || LABELS[type]}
    </span>
  );
}
