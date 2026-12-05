import React from "react";
import { getStrategyData } from "@/lib/store";
import { StrategyClient } from "@/components/StrategyClient";

export const dynamic = "force-dynamic";

export default function StrategyPage() {
  const { strategy, sources } = getStrategyData();
  if (!strategy) return <div className="p-6 text-xs text-[#71717A]">Strategy data unavailable.</div>;
  return (
    <StrategyClient
      strategy={strategy as Parameters<typeof StrategyClient>[0]["strategy"]}
      sources={sources as unknown as Parameters<typeof StrategyClient>[0]["sources"]}
    />
  );
}
