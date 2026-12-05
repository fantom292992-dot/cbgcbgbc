import React from "react";
import { getMetaMap, queryAll, queryOne } from "@/lib/db";
import { OverviewClient } from "@/components/OverviewClient";

export const dynamic = "force-dynamic";

export default function HomePage() {
  const meta = getMetaMap();
  const topNiches = queryAll<{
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
  }>("SELECT slug, name, category, weighted_total, rank_overall, rank_fastest_ypp, rank_long_term_revenue, shortlisted, small_repeatable_channels, small_30d_breakouts, median_views_per_day, score_safety, confidence, rpm_tier, format_focus FROM niches ORDER BY rank_overall ASC LIMIT 8");

  const formatStats = queryAll<{
    format: string;
    cnt: number;
    avg_views: number;
    avg_vpd: number;
    small_breakouts: number;
  }>(`
    SELECT format,
           COUNT(*) as cnt,
           ROUND(AVG(view_count), 0) as avg_views,
           ROUND(AVG(views_per_day), 0) as avg_vpd,
           SUM(CASE WHEN subscriber_count <= 50000 AND view_count >= 20000 THEN 1 ELSE 0 END) as small_breakouts
    FROM videos
    WHERE is_english_tier1 = 1
    GROUP BY format
  `);

  const stratRow = queryOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'");
  const strategy = stratRow ? JSON.parse(stratRow.data_json) : null;

  return <OverviewClient meta={meta} topNiches={topNiches} formatStats={formatStats} strategy={strategy} />;
}
