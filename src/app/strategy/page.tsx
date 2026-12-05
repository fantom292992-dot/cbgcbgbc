import React from "react";
import { queryAll, queryOne } from "@/lib/db";
import { StrategyClient } from "@/components/StrategyClient";

export const dynamic = "force-dynamic";

export default function StrategyPage() {
  const row = queryOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'");
  const sources = queryAll<{ id: number; title: string; url: string; category: string; verified_date: string; notes: string }>("SELECT * FROM sources ORDER BY id ASC");
  const strategy = row ? JSON.parse(row.data_json) : null;
  if (!strategy) return <div className="p-6 text-xs text-[#71717A]">Strategy data unavailable.</div>;
  return <StrategyClient strategy={strategy} sources={sources} />;
}
