import fs from "fs";
import path from "path";
import snapshotData from "@/data/db_snapshot.json";

export interface SqliteStatement {
  all: (...params: unknown[]) => Record<string, unknown>[];
  get: (...params: unknown[]) => Record<string, unknown> | undefined;
}

export interface SqliteDatabase {
  prepare: (sql: string) => SqliteStatement;
  close: () => void;
}

interface SnapshotShape {
  meta_info: Record<string, string>;
  niches: Array<Record<string, unknown>>;
  channels: Array<Record<string, unknown>>;
  videos: Array<Record<string, unknown>>;
  deep_analyses: Array<Record<string, unknown>>;
  monetization_models: Array<Record<string, unknown>>;
  production_models: Array<Record<string, unknown>>;
  strategy: Record<string, unknown>;
  monetization_globals: Record<string, unknown>;
  audit_summary?: Record<string, unknown>;
  sensitivity_analysis?: Record<string, unknown>;
  sources: Array<Record<string, unknown>>;
}

const SNAPSHOT = snapshotData as unknown as SnapshotShape;
const DB_PATH = path.join(process.cwd(), "data", "database", "youtube_intel.db");

function tryOpenSqlite(): SqliteDatabase | null {
  if (process.env.FORCE_SNAPSHOT === "1") return null;
  try {
    if (!fs.existsSync(DB_PATH)) return null;
    const proc = process as unknown as {
      getBuiltinModule?: (id: string) => {
        DatabaseSync: new (p: string, opts?: { readOnly?: boolean }) => SqliteDatabase;
      } | undefined;
    };
    const sqliteMod = proc.getBuiltinModule ? proc.getBuiltinModule("node:sqlite") : undefined;
    if (!sqliteMod?.DatabaseSync) return null;
    return new sqliteMod.DatabaseSync(DB_PATH, { readOnly: true });
  } catch {
    return null;
  }
}

function querySqliteAll<T = Record<string, unknown>>(sql: string, params: unknown[] = []): T[] | null {
  const db = tryOpenSqlite();
  if (!db) return null;
  try {
    const rows = db.prepare(sql).all(...params);
    return rows.map((r) => Object.assign({}, r)) as T[];
  } catch {
    return null;
  } finally {
    try {
      db.close();
    } catch {
      // ignore close error
    }
  }
}

function querySqliteOne<T = Record<string, unknown>>(sql: string, params: unknown[] = []): T | null {
  const db = tryOpenSqlite();
  if (!db) return null;
  try {
    const row = db.prepare(sql).get(...params);
    return row ? (Object.assign({}, row) as T) : null;
  } catch {
    return null;
  } finally {
    try {
      db.close();
    } catch {
      // ignore close error
    }
  }
}

export function getMetaMap(): Record<string, string> {
  const rows = querySqliteAll<{ key: string; value: string }>("SELECT key, value FROM meta_info");
  if (rows && rows.length > 0) {
    const out: Record<string, string> = {};
    for (const r of rows) out[r.key] = r.value;
    return out;
  }
  return SNAPSHOT.meta_info;
}

export function getAuditSummary(): Record<string, unknown> {
  const row = querySqliteOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'audit_summary'");
  if (row) return JSON.parse(row.data_json);
  return SNAPSHOT.audit_summary || {};
}

export function getSensitivityAnalysis(): Record<string, unknown> {
  const row = querySqliteOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'sensitivity_analysis'");
  if (row) return JSON.parse(row.data_json);
  return SNAPSHOT.sensitivity_analysis || {};
}

export function getOverviewData() {
  const meta = getMetaMap();

  const sqlTopNiches = querySqliteAll<{
    slug: string;
    name: string;
    category: string;
    weighted_total: number;
    rank_overall: number;
    rank_fastest_ypp: number;
    rank_long_term_revenue: number;
    shortlisted: number;
    small_10k_repeatable_channels: number;
    small_repeatable_channels: number;
    small_30d_breakouts: number;
    median_views_per_day: number;
    score_safety: number;
    confidence: string;
    confidence_score: number;
    vidiq_validated: number;
    rpm_tier: string;
    format_focus: string;
  }>("SELECT slug, name, category, weighted_total, rank_overall, rank_fastest_ypp, rank_long_term_revenue, shortlisted, small_10k_repeatable_channels, small_repeatable_channels, small_30d_breakouts, median_views_per_day, score_safety, confidence, confidence_score, vidiq_validated, rpm_tier, format_focus FROM niches WHERE rank_overall <= 5 OR slug IN ('3d-engineering-explainers', 'animated-storytelling') ORDER BY rank_overall ASC");

  const topNiches = sqlTopNiches ?? SNAPSHOT.niches
    .filter((n) => {
      const r = (n.ranks || {}) as Record<string, number>;
      return r.overall <= 5 || n.slug === "3d-engineering-explainers" || n.slug === "animated-storytelling";
    })
    .map((n) => {
      const ranks = (n.ranks || {}) as Record<string, number>;
      const metrics = (n.metrics || {}) as Record<string, number>;
      const scores = (n.scores || {}) as Record<string, number>;
      const dq = (n.data_quality || {}) as Record<string, unknown>;
      return {
        slug: String(n.slug),
        name: String(n.name),
        category: String(n.category),
        weighted_total: Number(n.weighted_total),
        rank_overall: Number(ranks.overall),
        rank_fastest_ypp: Number(ranks.fastest_ypp),
        rank_long_term_revenue: Number(ranks.long_term_revenue),
        shortlisted: n.shortlisted ? 1 : 0,
        small_10k_repeatable_channels: Number(metrics.small_10k_repeatable_channels || 0),
        small_repeatable_channels: Number(metrics.small_repeatable_channels || 0),
        small_30d_breakouts: Number(metrics.small_30d_breakouts || 0),
        median_views_per_day: Number(metrics.median_views_per_day || 0),
        score_safety: Number(scores.monetization_safety || 0),
        confidence: String(n.confidence || ""),
        confidence_score: Number(dq.score_0_100 || 0),
        vidiq_validated: dq.vidiq_validated ? 1 : 0,
        rpm_tier: String(n.rpm_tier || ""),
        format_focus: String(n.format_focus || ""),
      };
    });

  const sqlFormatStats = querySqliteAll<{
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
    WHERE is_english_tier1 = 1 AND audit_valid = 1 AND window_bucket != 'outside_90d_stale'
    GROUP BY format
  `);

  let formatStats = sqlFormatStats;
  if (!formatStats) {
    const groups: Record<string, Array<Record<string, unknown>>> = {};
    for (const v of SNAPSHOT.videos) {
      if (Number(v.is_english_tier1) !== 1 || Number(v.audit_valid) !== 1 || v.window_bucket === "outside_90d_stale") continue;
      const fmt = String(v.format || "long_form");
      (groups[fmt] ||= []).push(v);
    }
    formatStats = Object.entries(groups).map(([format, list]) => {
      const views = list.map((x) => x.view_count as number).filter((x) => typeof x === "number");
      const vpds = list.map((x) => x.views_per_day as number).filter((x) => typeof x === "number");
      const smallBreakouts = list.filter(
        (x) => typeof x.subscriber_count === "number" && x.subscriber_count <= 50000 && typeof x.view_count === "number" && x.view_count >= 20000
      ).length;
      return {
        format,
        cnt: list.length,
        avg_views: views.length ? Math.round(views.reduce((a, b) => a + b, 0) / views.length) : 0,
        avg_vpd: vpds.length ? Math.round(vpds.reduce((a, b) => a + b, 0) / vpds.length) : 0,
        small_breakouts: smallBreakouts,
      };
    });
  }

  const sqlStrat = querySqliteOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'");
  const strategy = sqlStrat ? JSON.parse(sqlStrat.data_json) : SNAPSHOT.strategy;

  const sqlSources = querySqliteAll("SELECT * FROM sources ORDER BY id ASC");
  const sources = sqlSources ?? SNAPSHOT.sources;

  const auditSummary = getAuditSummary();

  return { meta, topNiches, formatStats, sources, strategy, auditSummary };
}

export function getAllNiches<T = Record<string, unknown>>(): T[] {
  const rows = querySqliteAll<{ data_json: string }>("SELECT data_json FROM niches ORDER BY rank_overall ASC");
  if (rows) return rows.map((r) => JSON.parse(r.data_json) as T);
  return SNAPSHOT.niches as unknown as T[];
}

export function getNicheOptions(): Array<{ slug: string; name: string }> {
  const rows = querySqliteAll<{ slug: string; name: string }>("SELECT slug, name FROM niches ORDER BY rank_overall ASC");
  if (rows) return rows;
  return SNAPSHOT.niches.map((n) => ({ slug: String(n.slug), name: String(n.name) }));
}

export function getFilteredChannels(opts?: {
  niche?: string;
  tier?: string;
  repeatability?: string;
  auditStatus?: string;
  q?: string;
}) {
  const niche = opts?.niche || "all";
  const tier = opts?.tier || "all";
  const rep = opts?.repeatability || "all";
  const auditStatus = opts?.auditStatus || "all";
  const q = (opts?.q || "").trim().toLowerCase();

  const where: string[] = [];
  const params: unknown[] = [];
  if (niche !== "all") { where.push("(audited_niche = ? OR original_niche = ?)"); params.push(niche, niche); }
  if (tier === "small_all") { where.push("channel_tier IN ('nano_<1k', 'emerging_1k_10k', 'small_10k_50k')"); }
  else if (tier === "under_10k") { where.push("channel_tier IN ('nano_<1k', 'emerging_1k_10k')"); }
  else if (tier !== "all") { where.push("channel_tier = ?"); params.push(tier); }
  if (rep !== "all") { where.push("repeatability_status = ?"); params.push(rep); }
  if (auditStatus === "valid") { where.push("audit_valid = 1"); }
  else if (auditStatus === "excluded") { where.push("audit_valid = 0"); }
  else if (auditStatus !== "all") { where.push("audit_status = ?"); params.push(auditStatus); }
  if (q) { where.push("(LOWER(channel_name) LIKE ? OR LOWER(COALESCE(audited_niche, original_niche)) LIKE ?)"); params.push(`%${q}%`, `%${q}%`); }

  const whereSql = where.length ? `WHERE ${where.join(" AND ")}` : "";
  const sqlRows = querySqliteAll<{ data_json: string }>(
    `SELECT data_json FROM channels ${whereSql} ORDER BY audit_valid DESC, (median_views IS NULL) ASC, median_views DESC`,
    params
  );
  if (sqlRows) return sqlRows.map((r) => JSON.parse(r.data_json));

  return SNAPSHOT.channels.filter((c) => {
    if (niche !== "all" && c.audited_niche !== niche && c.original_niche !== niche) return false;
    if (tier === "small_all" && !["nano_<1k", "emerging_1k_10k", "small_10k_50k"].includes(String(c.channel_tier))) return false;
    if (tier === "under_10k" && !["nano_<1k", "emerging_1k_10k"].includes(String(c.channel_tier))) return false;
    if (tier !== "all" && tier !== "small_all" && tier !== "under_10k" && c.channel_tier !== tier) return false;
    if (rep !== "all" && c.repeatability_status !== rep) return false;
    if (auditStatus === "valid" && !c.audit_valid) return false;
    if (auditStatus === "excluded" && c.audit_valid) return false;
    if (auditStatus !== "all" && auditStatus !== "valid" && auditStatus !== "excluded" && c.audit_status !== auditStatus) return false;
    if (q) {
      const cname = String(c.channel_name || "").toLowerCase();
      const pn = String(c.audited_niche || c.original_niche || "").toLowerCase();
      if (!cname.includes(q) && !pn.includes(q)) return false;
    }
    return true;
  });
}

const ALLOWED_VIDEO_SORTS: Record<string, string> = {
  view_count: "view_count",
  views_per_day: "views_per_day",
  views_to_subs_ratio: "views_to_subs_ratio",
  subscriber_count: "subscriber_count",
  publication_date: "publication_date",
  vph: "vph",
  channel_outlier_multiplier: "channel_outlier_multiplier",
  duration_sec: "duration_sec",
};

export function getFilteredVideos(opts: {
  q?: string;
  niche?: string;
  format?: string;
  smallOnly?: boolean;
  englishOnly?: boolean;
  validOnly?: boolean;
  windowDays?: string;
  vidiqOnly?: boolean;
  sort?: string;
  dir?: string;
  page?: number;
  pageSize?: number;
}) {
  const search = (opts.q || "").trim().toLowerCase();
  const niche = opts.niche || "all";
  const format = opts.format || "all";
  const smallOnly = Boolean(opts.smallOnly);
  const englishOnly = opts.englishOnly !== false;
  const validOnly = opts.validOnly !== false;
  const windowDays = opts.windowDays || "all";
  const vidiqOnly = Boolean(opts.vidiqOnly);
  const sortKey = ALLOWED_VIDEO_SORTS[opts.sort || "view_count"] || "view_count";
  const sortDir = opts.dir === "asc" ? "ASC" : "DESC";
  const page = Math.max(1, opts.page || 1);
  const pageSize = Math.min(1000, Math.max(10, opts.pageSize || 50));

  const where: string[] = [];
  const params: unknown[] = [];
  if (englishOnly) where.push("is_english_tier1 = 1");
  if (validOnly) where.push("audit_valid = 1");
  if (niche !== "all") { where.push("niche_slug = ?"); params.push(niche); }
  if (format !== "all") { where.push("format = ?"); params.push(format); }
  if (smallOnly) where.push("subscriber_count IS NOT NULL AND subscriber_count <= 50000");
  if (windowDays === "30") where.push("age_days IS NOT NULL AND age_days <= 30.0");
  else if (windowDays === "90") where.push("age_days IS NOT NULL AND age_days <= 90.0");
  else if (windowDays === "stale") where.push("window_bucket = 'outside_90d_stale'");
  if (vidiqOnly) where.push("(vph IS NOT NULL OR vidiq_outlier_score IS NOT NULL)");
  if (search) {
    where.push("(LOWER(title) LIKE ? OR LOWER(channel_name) LIKE ? OR LOWER(niche_slug) LIKE ?)");
    params.push(`%${search}%`, `%${search}%`, `%${search}%`);
  }

  const whereSql = where.length ? `WHERE ${where.join(" AND ")}` : "";
  const countRow = querySqliteOne<{ total: number }>(`SELECT COUNT(*) as total FROM videos ${whereSql}`, params);
  if (countRow) {
    const offset = (page - 1) * pageSize;
    const rows = querySqliteAll(
      `SELECT id, video_id, niche_slug, audit_status, audit_valid, window_bucket, matched_niches,
              title, url, channel_name, channel_id, channel_url,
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
    if (rows) return { total: countRow.total, page, pageSize, videos: rows };
  }

  const filtered = SNAPSHOT.videos.filter((v) => {
    if (englishOnly && Number(v.is_english_tier1) !== 1) return false;
    if (validOnly && Number(v.audit_valid) !== 1) return false;
    if (niche !== "all" && v.niche_slug !== niche) return false;
    if (format !== "all" && v.format !== format) return false;
    if (smallOnly && (typeof v.subscriber_count !== "number" || v.subscriber_count > 50000)) return false;
    if (windowDays === "30" && (typeof v.age_days !== "number" || v.age_days > 30.0)) return false;
    if (windowDays === "90" && (typeof v.age_days !== "number" || v.age_days > 90.0)) return false;
    if (windowDays === "stale" && v.window_bucket !== "outside_90d_stale") return false;
    if (vidiqOnly && v.vph === null && !v.vidiq_outlier_score) return false;
    if (search) {
      const hay = `${v.title || ""} ${v.channel_name || ""} ${v.niche_slug || ""}`.toLowerCase();
      if (!hay.includes(search)) return false;
    }
    return true;
  });

  filtered.sort((a, b) => {
    const av = a[sortKey];
    const bv = b[sortKey];
    if (av === null || av === undefined) return 1;
    if (bv === null || bv === undefined) return -1;
    if (typeof av === "number" && typeof bv === "number") {
      return sortDir === "ASC" ? av - bv : bv - av;
    }
    return sortDir === "ASC"
      ? String(av).localeCompare(String(bv))
      : String(bv).localeCompare(String(av));
  });

  const offset = (page - 1) * pageSize;
  return {
    total: filtered.length,
    page,
    pageSize,
    videos: filtered.slice(offset, offset + pageSize),
  };
}

export function getDeepAnalyses<T = Record<string, unknown>>(niche = "all"): T[] {
  const rows = niche !== "all"
    ? querySqliteAll<{ data_json: string }>("SELECT data_json FROM deep_analyses WHERE niche_slug = ? ORDER BY is_flagship DESC, view_count DESC", [niche])
    : querySqliteAll<{ data_json: string }>("SELECT data_json FROM deep_analyses ORDER BY is_flagship DESC, view_count DESC");
  if (rows) return rows.map((r) => JSON.parse(r.data_json) as T);
  const all = SNAPSHOT.deep_analyses as unknown as Array<Record<string, unknown>>;
  return (niche !== "all" ? all.filter((a) => a.niche_slug === niche) : all) as unknown as T[];
}

export function getMonetizationData() {
  const rows = querySqliteAll<{ data_json: string }>("SELECT data_json FROM monetization_models");
  const globalsRow = querySqliteOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'monetization_globals'");
  if (rows && globalsRow) {
    return {
      ...JSON.parse(globalsRow.data_json),
      niches: rows.map((r) => JSON.parse(r.data_json)),
    };
  }
  return {
    ...SNAPSHOT.monetization_globals,
    niches: SNAPSHOT.monetization_models,
  };
}

export function getProductionData() {
  const rows = querySqliteAll<{ data_json: string }>("SELECT data_json FROM production_models ORDER BY total_hours_per_video ASC");
  if (rows) return rows.map((r) => JSON.parse(r.data_json));
  return SNAPSHOT.production_models;
}

export function getStrategyData() {
  const row = querySqliteOne<{ data_json: string }>("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'");
  const sources = querySqliteAll("SELECT * FROM sources ORDER BY id ASC");
  return {
    strategy: row ? JSON.parse(row.data_json) : SNAPSHOT.strategy,
    sources: sources ?? SNAPSHOT.sources,
    auditSummary: getAuditSummary(),
  };
}

export function getCsvRows(table: string): Record<string, unknown>[] {
  if (table === "niches") {
    const sqlRows = querySqliteAll(`SELECT slug, name, category, weighted_total, rank_overall, rank_fastest_ypp, rank_long_term_revenue, rank_difficulty_balance, shortlisted, confidence, confidence_score, vidiq_validated, score_demand, score_growth, score_new_channel, score_competition_ease, score_monetization, score_production, score_repeatability, score_sustainability, score_safety, english_videos, videos_30d, long_form_videos, shorts_videos, median_views, median_views_per_day, small_30d_breakouts, small_10k_repeatable_channels, small_repeatable_channels, sampled_channels, excluded_channels, vidiq_overall_score, vidiq_volume, vidiq_competition FROM niches ORDER BY rank_overall ASC`);
    if (sqlRows) return sqlRows;
    return SNAPSHOT.niches.map((n) => {
      const r = (n.ranks || {}) as Record<string, unknown>;
      const s = (n.scores || {}) as Record<string, unknown>;
      const m = (n.metrics || {}) as Record<string, unknown>;
      const dq = (n.data_quality || {}) as Record<string, unknown>;
      const vq = (n.vidiq_search || {}) as Record<string, unknown>;
      return {
        slug: n.slug, name: n.name, category: n.category, weighted_total: n.weighted_total,
        rank_overall: r.overall, rank_fastest_ypp: r.fastest_ypp, rank_long_term_revenue: r.long_term_revenue,
        rank_difficulty_balance: r.difficulty_balance, shortlisted: n.shortlisted ? 1 : 0, confidence: n.confidence,
        confidence_score: dq.score_0_100 ?? null, vidiq_validated: dq.vidiq_validated ? 1 : 0,
        score_demand: s.current_demand, score_growth: s.growth_momentum, score_new_channel: s.new_channel_opportunity,
        score_competition_ease: s.competition_ease, score_monetization: s.monetization_potential,
        score_production: s.production_feasibility, score_repeatability: s.repeatability,
        score_sustainability: s.long_term_sustainability, score_safety: s.monetization_safety,
        english_videos: m.english_videos, videos_30d: m.videos_30d, long_form_videos: m.long_form_videos, shorts_videos: m.shorts_videos,
        median_views: m.median_views, median_views_per_day: m.median_views_per_day,
        small_30d_breakouts: m.small_30d_breakouts, small_10k_repeatable_channels: m.small_10k_repeatable_channels,
        small_repeatable_channels: m.small_repeatable_channels, sampled_channels: m.sampled_channels, excluded_channels: m.excluded_channels,
        vidiq_overall_score: vq.overall_score ?? null, vidiq_volume: vq.volume ?? null, vidiq_competition: vq.competition ?? null,
      };
    });
  }
  if (table === "channels") {
    const sqlRows = querySqliteAll(`SELECT channel_id, channel_name, channel_url, original_niche, audited_niche, audit_status, audit_valid, dominant_format, narration_profile, subscriber_count, channel_tier, recent_sampled_count, median_views, mean_views, max_views, strong_hits_20k, outlier_hits_2x_median, outlier_hits_2x_subs, repeatability_status, best_discovered_views, best_views_to_subs, audit_reason, collected_at, data_source FROM channels ORDER BY audit_valid DESC, (median_views IS NULL) ASC, median_views DESC`);
    if (sqlRows) return sqlRows;
    return SNAPSHOT.channels.map((c) => ({
      channel_id: c.channel_id, channel_name: c.channel_name, channel_url: c.channel_url,
      original_niche: c.original_niche, audited_niche: c.audited_niche, audit_status: c.audit_status, audit_valid: c.audit_valid ? 1 : 0,
      dominant_format: c.dominant_format, narration_profile: c.narration_profile,
      subscriber_count: c.subscriber_count, channel_tier: c.channel_tier,
      recent_sampled_count: c.recent_sampled_count, median_views: c.median_views, mean_views: c.mean_views,
      max_views: c.max_views, strong_hits_20k: c.strong_hits_20k, outlier_hits_2x_median: c.outlier_hits_2x_median,
      outlier_hits_2x_subs: c.outlier_hits_2x_subs, repeatability_status: c.repeatability_status,
      best_discovered_views: c.best_discovered_views, best_views_to_subs: c.best_views_to_subs,
      audit_reason: c.audit_reason, collected_at: c.collected_at, data_source: c.data_source,
    }));
  }
  const sqlRows = querySqliteAll(`SELECT video_id, niche_slug, audit_status, audit_valid, window_bucket, matched_niches, title, url, channel_name, channel_id, publication_date, age_days, view_count, like_count, comment_count, subscriber_count, duration_sec, format, views_per_day, views_to_subs_ratio, vph_display, vidiq_outlier_score, vidiq_engagement_pct, vidiq_seo_score, channel_median_views, channel_outlier_multiplier, channel_repeatability, is_english_tier1, has_captions, collected_at, data_source FROM videos ORDER BY view_count DESC`);
  if (sqlRows) return sqlRows;
  return SNAPSHOT.videos;
}

export function getExportJson(table: string): unknown {
  if (table === "niches") return getAllNiches();
  if (table === "channels") return getFilteredChannels();
  if (table === "videos") return getFilteredVideos({ page: 1, pageSize: 1000, englishOnly: false, validOnly: false }).videos;
  if (table === "analyses") return getDeepAnalyses();
  const strat = getStrategyData();
  return {
    meta: getMetaMap(),
    audit_summary: getAuditSummary(),
    sensitivity_analysis: getSensitivityAnalysis(),
    niches: getAllNiches(),
    channels: getFilteredChannels(),
    videos: getFilteredVideos({ page: 1, pageSize: 1000, englishOnly: false, validOnly: false }).videos,
    deep_analyses: getDeepAnalyses(),
    monetization: getMonetizationData().niches,
    production: getProductionData(),
    strategy: strat.strategy,
    sources: strat.sources,
  };
}
