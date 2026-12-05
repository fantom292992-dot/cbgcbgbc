import { NextRequest, NextResponse } from "next/server";
import { queryAll } from "@/lib/db";

export const dynamic = "force-dynamic";

function esc(val: unknown): string {
  if (val === null || val === undefined) return "";
  const s = String(val);
  if (s.includes(",") || s.includes('"') || s.includes("\n")) {
    return `"${s.replace(/"/g, '""')}"`;
  }
  return s;
}

function toCsv(rows: Record<string, unknown>[]): string {
  if (!rows.length) return "";
  const headers = Object.keys(rows[0]);
  const lines = [headers.join(",")];
  for (const r of rows) {
    lines.push(headers.map((h) => esc(r[h])).join(","));
  }
  return lines.join("\n");
}

export async function GET(req: NextRequest) {
  const table = req.nextUrl.searchParams.get("table") || "videos";
  let rows: Record<string, unknown>[] = [];
  let filename = `youtube_intel_${table}_2026-12-05.csv`;

  if (table === "niches") {
    rows = queryAll(`SELECT slug, name, category, weighted_total, rank_overall, rank_fastest_ypp, rank_long_term_revenue, rank_difficulty_balance, shortlisted, confidence, score_demand, score_growth, score_new_channel, score_competition_ease, score_monetization, score_production, score_repeatability, score_sustainability, score_safety, english_videos, long_form_videos, shorts_videos, median_views, median_views_per_day, small_30d_breakouts, small_repeatable_channels, vidiq_overall_score, vidiq_volume, vidiq_competition FROM niches ORDER BY rank_overall ASC`);
  } else if (table === "channels") {
    rows = queryAll(`SELECT channel_id, channel_name, channel_url, primary_niche, subscriber_count, channel_tier, recent_sampled_count, median_views, mean_views, max_views, strong_hits_20k, outlier_hits_2x_median, outlier_hits_2x_subs, repeatability_status, best_discovered_views, best_views_to_subs, collected_at, data_source FROM channels ORDER BY (median_views IS NULL) ASC, median_views DESC`);
  } else {
    filename = "youtube_intel_videos_2026-12-05.csv";
    rows = queryAll(`SELECT video_id, niche_slug, title, url, channel_name, channel_id, publication_date, age_days, view_count, like_count, comment_count, subscriber_count, duration_sec, format, views_per_day, views_to_subs_ratio, vph_display, vidiq_outlier_score, vidiq_engagement_pct, vidiq_seo_score, channel_median_views, channel_outlier_multiplier, channel_repeatability, is_english_tier1, has_captions, collected_at, data_source FROM videos ORDER BY view_count DESC`);
  }

  const csv = toCsv(rows);
  return new NextResponse(csv, {
    status: 200,
    headers: {
      "Content-Type": "text/csv; charset=utf-8",
      "Content-Disposition": `attachment; filename="${filename}"`,
    },
  });
}
