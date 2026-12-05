import { NextRequest, NextResponse } from "next/server";
import { queryAll, queryOne } from "@/lib/db";

export const dynamic = "force-dynamic";

const ALLOWED_SORTS: Record<string, string> = {
  view_count: "view_count",
  views_per_day: "views_per_day",
  views_to_subs_ratio: "views_to_subs_ratio",
  subscriber_count: "subscriber_count",
  publication_date: "publication_date",
  vph: "vph",
  channel_outlier_multiplier: "channel_outlier_multiplier",
  duration_sec: "duration_sec",
};

export async function GET(req: NextRequest) {
  const sp = req.nextUrl.searchParams;
  const search = (sp.get("q") || "").trim().toLowerCase();
  const niche = sp.get("niche") || "all";
  const format = sp.get("format") || "all";
  const smallOnly = sp.get("smallOnly") === "1";
  const englishOnly = sp.get("englishOnly") !== "0";
  const windowDays = sp.get("window") || "all"; // 30 | 90 | all
  const vidiqOnly = sp.get("vidiqOnly") === "1";
  const sortKey = ALLOWED_SORTS[sp.get("sort") || "view_count"] || "view_count";
  const sortDir = sp.get("dir") === "asc" ? "ASC" : "DESC";
  const page = Math.max(1, parseInt(sp.get("page") || "1", 10));
  const pageSize = Math.min(100, Math.max(10, parseInt(sp.get("pageSize") || "50", 10)));

  const where: string[] = [];
  const params: unknown[] = [];

  if (englishOnly) where.push("is_english_tier1 = 1");
  if (niche !== "all") {
    where.push("niche_slug = ?");
    params.push(niche);
  }
  if (format !== "all") {
    where.push("format = ?");
    params.push(format);
  }
  if (smallOnly) {
    where.push("subscriber_count IS NOT NULL AND subscriber_count <= 50000");
  }
  if (windowDays === "30") {
    where.push("age_days IS NOT NULL AND age_days <= 30.5");
  } else if (windowDays === "90") {
    where.push("age_days IS NOT NULL AND age_days <= 90.5");
  }
  if (vidiqOnly) {
    where.push("(vph IS NOT NULL OR vidiq_outlier_score IS NOT NULL)");
  }
  if (search) {
    where.push("(LOWER(title) LIKE ? OR LOWER(channel_name) LIKE ? OR LOWER(niche_slug) LIKE ?)");
    params.push(`%${search}%`, `%${search}%`, `%${search}%`);
  }

  const whereSql = where.length ? `WHERE ${where.join(" AND ")}` : "";
  const countRow = queryOne<{ total: number }>(`SELECT COUNT(*) as total FROM videos ${whereSql}`, params);
  const total = countRow?.total || 0;

  const offset = (page - 1) * pageSize;
  const rows = queryAll(
    `SELECT id, video_id, niche_slug, title, url, channel_name, channel_id, channel_url,
            publication_date, age_days, view_count, like_count, comment_count, subscriber_count,
            duration_sec, format, views_per_day, views_to_subs_ratio, vph, vph_display,
            vidiq_outlier_score, vidiq_engagement_pct, vidiq_seo_score, channel_median_views,
            channel_outlier_multiplier, channel_repeatability, is_english_tier1, language_note,
            has_captions, thumbnail_url, collected_at, data_source
     FROM videos
     ${whereSql}
     ORDER BY (${sortKey} IS NULL) ASC, ${sortKey} ${sortDir}
     LIMIT ? OFFSET ?`,
    [...params, pageSize, offset]
  );

  return NextResponse.json({ total, page, pageSize, videos: rows });
}
