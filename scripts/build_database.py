import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "database" / "youtube_intel.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
if DB_PATH.exists():
    DB_PATH.unlink()

PROCESSED = ROOT / "research" / "processed-data"
VA_DIR = ROOT / "research" / "video-analysis"
NICHE_DIR = ROOT / "research" / "niche-analysis"
SOURCES_DIR = ROOT / "research" / "sources"


def main():
    niches = json.loads((PROCESSED / "niches_scored.json").read_text(encoding="utf-8"))
    channels = json.loads((PROCESSED / "channels_audited.json").read_text(encoding="utf-8"))
    videos = json.loads((PROCESSED / "videos_audited.json").read_text(encoding="utf-8"))
    analyses = json.loads((VA_DIR / "analyses.json").read_text(encoding="utf-8"))
    monetization = json.loads((PROCESSED / "monetization_models.json").read_text(encoding="utf-8"))
    production = json.loads((PROCESSED / "production_models.json").read_text(encoding="utf-8"))
    strategy = json.loads((PROCESSED / "strategy.json").read_text(encoding="utf-8"))
    audit_summary = json.loads((PROCESSED / "audit_summary.json").read_text(encoding="utf-8"))
    sensitivity = json.loads((NICHE_DIR / "sensitivity_analysis.json").read_text(encoding="utf-8"))
    policies = json.loads((SOURCES_DIR / "ypp_policies.json").read_text(encoding="utf-8"))

    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    cur.executescript("""
    PRAGMA journal_mode=DELETE;

    CREATE TABLE meta_info (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    );

    CREATE TABLE niches (
        slug TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        format_focus TEXT,
        rpm_tier TEXT,
        weighted_total REAL NOT NULL,
        rank_overall INTEGER NOT NULL,
        rank_fastest_ypp INTEGER NOT NULL,
        rank_long_term_revenue INTEGER NOT NULL,
        rank_difficulty_balance INTEGER NOT NULL,
        rank_new_creator INTEGER NOT NULL,
        rank_multi_channel INTEGER NOT NULL,
        shortlisted INTEGER NOT NULL,
        confidence TEXT,
        confidence_score INTEGER,
        vidiq_validated INTEGER,
        score_demand REAL,
        score_growth REAL,
        score_new_channel REAL,
        score_competition_ease REAL,
        score_monetization REAL,
        score_production REAL,
        score_repeatability REAL,
        score_sustainability REAL,
        score_safety REAL,
        english_videos INTEGER,
        videos_30d INTEGER,
        long_form_videos INTEGER,
        shorts_videos INTEGER,
        median_views REAL,
        median_views_per_day REAL,
        small_30d_breakouts INTEGER,
        small_10k_repeatable_channels INTEGER,
        small_repeatable_channels INTEGER,
        sampled_channels INTEGER,
        excluded_channels INTEGER,
        vidiq_overall_score INTEGER,
        vidiq_volume TEXT,
        vidiq_competition TEXT,
        data_json TEXT NOT NULL
    );

    CREATE TABLE channels (
        channel_id TEXT PRIMARY KEY,
        channel_name TEXT NOT NULL,
        channel_url TEXT,
        channel_handle TEXT,
        primary_niche TEXT,
        original_niche TEXT,
        audited_niche TEXT,
        audit_status TEXT NOT NULL,
        audit_valid INTEGER NOT NULL,
        audit_reason TEXT,
        dominant_format TEXT,
        narration_profile TEXT,
        subscriber_count INTEGER,
        channel_tier TEXT,
        recent_sampled_count INTEGER,
        median_views REAL,
        mean_views REAL,
        max_views INTEGER,
        strong_hits_20k INTEGER,
        outlier_hits_2x_median INTEGER,
        outlier_hits_2x_subs INTEGER,
        repeatability_status TEXT,
        best_discovered_views INTEGER,
        best_views_to_subs REAL,
        vidiq_total_views_display TEXT,
        vidiq_total_uploads INTEGER,
        collected_at TEXT,
        data_source TEXT,
        data_json TEXT NOT NULL
    );

    CREATE TABLE videos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        video_id TEXT NOT NULL UNIQUE,
        niche_slug TEXT NOT NULL,
        audit_status TEXT NOT NULL,
        audit_valid INTEGER NOT NULL,
        window_bucket TEXT NOT NULL,
        matched_niches TEXT,
        title TEXT,
        url TEXT NOT NULL,
        channel_name TEXT,
        channel_id TEXT,
        channel_url TEXT,
        publication_date TEXT,
        age_days REAL,
        view_count INTEGER,
        like_count INTEGER,
        comment_count INTEGER,
        subscriber_count INTEGER,
        duration_sec INTEGER,
        format TEXT,
        views_per_day REAL,
        views_to_subs_ratio REAL,
        vph REAL,
        vph_display TEXT,
        vidiq_outlier_score TEXT,
        vidiq_engagement_pct TEXT,
        vidiq_seo_score TEXT,
        channel_median_views REAL,
        channel_outlier_multiplier REAL,
        channel_repeatability TEXT,
        is_english_tier1 INTEGER,
        language_note TEXT,
        has_captions INTEGER,
        thumbnail_url TEXT,
        collected_at TEXT,
        data_source TEXT,
        data_json TEXT NOT NULL
    );

    CREATE INDEX idx_videos_niche ON videos(niche_slug);
    CREATE INDEX idx_videos_format ON videos(format);
    CREATE INDEX idx_videos_subs ON videos(subscriber_count);
    CREATE INDEX idx_videos_views ON videos(view_count);
    CREATE INDEX idx_videos_valid ON videos(audit_valid);
    CREATE INDEX idx_channels_valid ON channels(audit_valid);

    CREATE TABLE deep_analyses (
        video_id TEXT PRIMARY KEY,
        niche_slug TEXT NOT NULL,
        title TEXT,
        url TEXT,
        channel_name TEXT,
        format TEXT,
        view_count INTEGER,
        subscriber_count INTEGER,
        is_flagship INTEGER,
        is_metadata_visual_only INTEGER,
        analysis_depth_label TEXT,
        inspection_method TEXT,
        transcript_status TEXT,
        words_per_minute REAL,
        local_thumbnail TEXT,
        local_keyframe_sheet TEXT,
        data_json TEXT NOT NULL
    );

    CREATE TABLE monetization_models (
        niche_slug TEXT PRIMARY KEY,
        niche_name TEXT NOT NULL,
        safety_score REAL,
        lf_rpm_moderate REAL,
        shorts_rpm_moderate REAL,
        realistic_tier1_month INTEGER,
        realistic_tier2_month INTEGER,
        data_json TEXT NOT NULL
    );

    CREATE TABLE production_models (
        niche_slug TEXT PRIMARY KEY,
        niche_name TEXT NOT NULL,
        total_hours_per_video REAL,
        estimated_cost_per_video_usd REAL,
        weekly_output_capacity TEXT,
        technical_difficulty TEXT,
        fits_budget_and_time INTEGER,
        data_json TEXT NOT NULL
    );

    CREATE TABLE strategy_recommendations (
        id TEXT PRIMARY KEY,
        data_json TEXT NOT NULL
    );

    CREATE TABLE sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        url TEXT NOT NULL,
        category TEXT NOT NULL,
        verified_date TEXT NOT NULL,
        notes TEXT
    );
    """)

    meta_items = {
        "research_anchor_date": "2026-12-05",
        "window_30d": "2026-11-05 to 2026-12-05",
        "window_90d": "2026-09-06 to 2026-12-05",
        "total_niches": str(len(niches)),
        "raw_video_rows": str(audit_summary["videos"]["raw_rows"]),
        "total_video_rows": str(len(videos)),
        "unique_videos": str(len(videos)),
        "english_tier1_rows": str(audit_summary["videos"]["english_tier1_unique"]),
        "audit_valid_english_videos": str(audit_summary["videos"]["audit_valid_english_unique"]),
        "valid_niche_videos_90d": str(sum(n["metrics"]["english_videos"] for n in niches)),
        "valid_niche_videos_30d": str(sum(n["metrics"]["videos_30d"] for n in niches)),
        "stale_over_90d_excluded": str(audit_summary["videos"]["stale_over_90d_excluded_from_window_stats"]),
        "shorts_rows": str(sum(1 for v in videos if v.get("format") == "shorts")),
        "total_channels_sampled": str(len(channels)),
        "valid_channels_count": str(audit_summary["channels"]["valid_retained"]),
        "excluded_channels_count": str(audit_summary["channels"]["excluded_total"]),
        "reclassified_channels_count": str(audit_summary["channels"]["reclassified_to_true_niche"]),
        "small_repeatable_channels": str(audit_summary["channels"]["repeatable_valid_le_50k"]),
        "small_10k_repeatable_channels": str(audit_summary["channels"]["repeatable_valid_lt_10k"]),
        "deep_analyses_count": str(len(analyses)),
        "transcript_available_count": str(audit_summary["deep_analyses"]["with_transcript"]),
        "metadata_visual_only_count": str(audit_summary["deep_analyses"]["metadata_visual_only"]),
        "flagship_storyboards_count": str(audit_summary["deep_analyses"]["flagship_storyboards"]),
        "vidiq_search_queries_count": "13",
        "vidiq_watch_audits_count": "18",
        "vidiq_vph_populated_count": str(audit_summary["videos"]["vidiq_vph_populated"]),
    }
    for k, v in meta_items.items():
        cur.execute("INSERT INTO meta_info (key, value) VALUES (?, ?)", (k, v))

    for n in niches:
        s = n["scores"]
        r = n["ranks"]
        m = n["metrics"]
        dq = n["data_quality"]
        vq = n.get("vidiq_search") or {}
        cur.execute("""
            INSERT INTO niches VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            n["slug"], n["name"], n["category"], n["format_focus"], n["rpm_tier"],
            n["weighted_total"], r["overall"], r["fastest_ypp"], r["long_term_revenue"],
            r["difficulty_balance"], r["new_creator"], r["multi_channel"],
            1 if n["shortlisted"] else 0, n["confidence"], dq["score_0_100"],
            1 if dq["vidiq_validated"] else 0,
            s["current_demand"], s["growth_momentum"], s["new_channel_opportunity"],
            s["competition_ease"], s["monetization_potential"], s["production_feasibility"],
            s["repeatability"], s["long_term_sustainability"], s["monetization_safety"],
            m["english_videos"], m["videos_30d"], m["long_form_videos"], m["shorts_videos"],
            m["median_views"], m["median_views_per_day"], m["small_30d_breakouts"],
            m["small_10k_repeatable_channels"], m["small_repeatable_channels"],
            m["sampled_channels"], m["excluded_channels"],
            vq.get("overall_score"), vq.get("volume"), vq.get("competition"),
            json.dumps(n, ensure_ascii=False),
        ))

    for c in channels:
        cur.execute("""
            INSERT INTO channels VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            c["channel_id"], c["channel_name"], c.get("channel_url"), c.get("channel_handle"),
            c.get("primary_niche"), c.get("original_niche"), c.get("audited_niche"),
            c["audit_status"], 1 if c["audit_valid"] else 0, c.get("audit_reason"),
            c.get("dominant_format"), c.get("narration_profile"),
            c.get("subscriber_count"), c.get("channel_tier"),
            c.get("recent_sampled_count"), c.get("median_views"), c.get("mean_views"),
            c.get("max_views"), c.get("strong_hits_20k"), c.get("outlier_hits_2x_median"),
            c.get("outlier_hits_2x_subs"), c.get("repeatability_status"),
            c.get("best_discovered_views"), c.get("best_views_to_subs"),
            c.get("vidiq_total_views_display"), c.get("vidiq_total_uploads"),
            c.get("collected_at"), c.get("data_source"), json.dumps(c, ensure_ascii=False),
        ))

    for v in videos:
        cur.execute("""
            INSERT INTO videos (
                video_id, niche_slug, audit_status, audit_valid, window_bucket, matched_niches,
                title, url, channel_name, channel_id, channel_url,
                publication_date, age_days, view_count, like_count, comment_count, subscriber_count,
                duration_sec, format, views_per_day, views_to_subs_ratio, vph, vph_display,
                vidiq_outlier_score, vidiq_engagement_pct, vidiq_seo_score, channel_median_views,
                channel_outlier_multiplier, channel_repeatability, is_english_tier1, language_note,
                has_captions, thumbnail_url, collected_at, data_source, data_json
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            v["video_id"], v["niche_slug"], v["audit_status"], 1 if v["audit_valid"] else 0,
            v["window_bucket"], ", ".join(v.get("matched_niches") or [v["niche_slug"]]),
            v.get("title"), v["url"], v.get("channel_name"),
            v.get("channel_id"), v.get("channel_url"), v.get("publication_date"), v.get("age_days"),
            v.get("view_count"), v.get("like_count"), v.get("comment_count"), v.get("subscriber_count"),
            v.get("duration_sec"), v.get("format"), v.get("views_per_day"), v.get("views_to_subs_ratio"),
            v.get("vph"), v.get("vph_display"), v.get("vidiq_outlier_score"), v.get("vidiq_engagement_pct"),
            v.get("vidiq_seo_score"), v.get("channel_median_views"), v.get("channel_outlier_multiplier"),
            v.get("channel_repeatability"), 1 if v.get("is_english_tier1", True) else 0,
            v.get("language_note"), 1 if v.get("has_captions") else 0, v.get("thumbnail_url"),
            v.get("collected_at"), v.get("data_source"), json.dumps(v, ensure_ascii=False),
        ))

    for a in analyses:
        cur.execute("""
            INSERT INTO deep_analyses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            a["video_id"], a["niche_slug"], a.get("title"), a.get("url"), a.get("channel_name"),
            a.get("format"), a.get("view_count"), a.get("subscriber_count"),
            1 if a.get("is_flagship") else 0, 1 if a.get("is_metadata_visual_only") else 0,
            a.get("analysis_depth_label"), a.get("inspection_method"), a.get("transcript_status"),
            a.get("words_per_minute"), a.get("local_thumbnail"), a.get("local_keyframe_sheet"),
            json.dumps(a, ensure_ascii=False),
        ))

    for m in monetization["niches"]:
        cur.execute("""
            INSERT INTO monetization_models VALUES (?,?,?,?,?,?,?,?)
        """, (
            m["niche_slug"], m["niche_name"], m["safety_score"],
            m["rpm_estimates_usd"]["long_form_moderate"], m["rpm_estimates_usd"]["shorts_moderate"],
            m["ypp_scenarios"]["realistic"]["tier1_month"], m["ypp_scenarios"]["realistic"]["tier2_month"],
            json.dumps(m, ensure_ascii=False),
        ))

    for p in production:
        cur.execute("""
            INSERT INTO production_models VALUES (?,?,?,?,?,?,?,?)
        """, (
            p["niche_slug"], p["niche_name"], p["total_hours_per_video"],
            p["estimated_cost_per_video_usd"], p["weekly_output_capacity"],
            p["technical_difficulty"], 1 if p["fits_budget_and_time"] else 0,
            json.dumps(p, ensure_ascii=False),
        ))

    cur.execute("INSERT INTO strategy_recommendations VALUES (?, ?)", ("main_strategy", json.dumps(strategy, ensure_ascii=False)))
    cur.execute("INSERT INTO strategy_recommendations VALUES (?, ?)", ("monetization_globals", json.dumps({
        "verified_policies": monetization["verified_policies"],
        "shorts_vs_long_form_comparison": monetization["shorts_vs_long_form_comparison"],
    }, ensure_ascii=False)))
    cur.execute("INSERT INTO strategy_recommendations VALUES (?, ?)", ("audit_summary", json.dumps(audit_summary, ensure_ascii=False)))
    cur.execute("INSERT INTO strategy_recommendations VALUES (?, ?)", ("sensitivity_analysis", json.dumps(sensitivity, ensure_ascii=False)))

    sources_rows = [
        ("YouTube Partner Program overview & eligibility", "https://support.google.com/youtube/answer/72851?hl=en", "Official YPP Policy", "2026-12-05", "1,000 subs + 4,000 watch hours / 10M Shorts views"),
        ("Overview of the expanded YouTube Partner Program (Tier 1)", "https://support.google.com/youtube/answer/13429240?hl=en", "Official YPP Policy", "2026-12-05", "500 subs + 3 uploads/90d + 3,000 watch hrs or 3M Shorts views (fan funding only)"),
        ("YouTube channel monetization policies (Reused & Inauthentic Content)", "https://support.google.com/youtube/answer/1311392?hl=en", "Official YPP Policy", "2026-12-05", "Repetitious Content renamed Inauthentic Content; Reused Content rules; manual review"),
        ("Disclosing use of GenAI / Altered or synthetic content", "https://support.google.com/youtube/answer/14328491?hl=en", "Official YPP Policy", "2026-12-05", "Realistic synthetic faces/voices/events require disclosure; stylized 3D exempt"),
        ("YouTube Shorts monetization policies", "https://support.google.com/youtube/answer/12504220?hl=en", "Official YPP Policy", "2026-12-05", "45% allocated creator pool share after music deductions"),
        ("Age requirement for an AdSense account (Under-18 Guardian Policy)", "https://support.google.com/adsense/answer/14230?hl=en", "Official AdSense Policy", "2026-12-05", "18+ publisher age requirement; parent/guardian AdSense flow"),
        ("Public YouTube Search & Channel History Collection (yt-dlp 2026.10.26 + en-US header audit)", "https://www.youtube.com/", "Primary Market Data", "2026-12-05", "Unauthenticated search -> 741 unique videos; 195 channels sampled; 122 low-sub/unverified channels patched via en-US headers"),
        ("vidIQ Vision Chrome Extension (Free Tier Search & Watch Audits)", "https://vidiq.com/", "Third-Party Analytics", "2026-12-05", "13/23 niches Search Companion audited + 18/741 flagship watch-page VPH/Outlier/SEO audits"),
        ("Public Creator RPM Industry Benchmarks (AIR Media-Tech Secondary Estimate)", "https://air.io/en/monetization/what-is-rpm-on-youtube", "Secondary RPM Benchmark (Uncertain Estimate)", "2026-12-05", "Used solely to bound uncertain Tier-1 LF ($3.20-$16.50) vs Shorts ($0.04-$0.22) RPM estimates; private Studio RPMs unavailable"),
    ]
    for sr in sources_rows:
        cur.execute("INSERT INTO sources (title, url, category, verified_date, notes) VALUES (?,?,?,?,?)", sr)

    conn.commit()

    # Export clean snapshot JSON for read-only / serverless environments (e.g. Vercel Node 24)
    snap_dir = ROOT / "src" / "data"
    snap_dir.mkdir(parents=True, exist_ok=True)
    cur.row_factory = sqlite3.Row
    snapshot = {
        "meta_info": {r["key"]: r["value"] for r in cur.execute("SELECT key, value FROM meta_info").fetchall()},
        "niches": [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM niches ORDER BY rank_overall ASC").fetchall()],
        "channels": [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM channels ORDER BY audit_valid DESC, (median_views IS NULL) ASC, median_views DESC").fetchall()],
        "videos": [
            {
                "id": r["id"],
                "video_id": r["video_id"],
                "niche_slug": r["niche_slug"],
                "audit_status": r["audit_status"],
                "audit_valid": r["audit_valid"],
                "window_bucket": r["window_bucket"],
                "matched_niches": r["matched_niches"],
                "title": r["title"],
                "url": r["url"],
                "channel_name": r["channel_name"],
                "channel_id": r["channel_id"],
                "channel_url": r["channel_url"],
                "publication_date": r["publication_date"],
                "age_days": r["age_days"],
                "view_count": r["view_count"],
                "like_count": r["like_count"],
                "comment_count": r["comment_count"],
                "subscriber_count": r["subscriber_count"],
                "duration_sec": r["duration_sec"],
                "format": r["format"],
                "views_per_day": r["views_per_day"],
                "views_to_subs_ratio": r["views_to_subs_ratio"],
                "vph": r["vph"],
                "vph_display": r["vph_display"],
                "vidiq_outlier_score": r["vidiq_outlier_score"],
                "vidiq_engagement_pct": r["vidiq_engagement_pct"],
                "vidiq_seo_score": r["vidiq_seo_score"],
                "channel_median_views": r["channel_median_views"],
                "channel_outlier_multiplier": r["channel_outlier_multiplier"],
                "channel_repeatability": r["channel_repeatability"],
                "is_english_tier1": r["is_english_tier1"],
                "language_note": r["language_note"],
                "has_captions": r["has_captions"],
                "thumbnail_url": r["thumbnail_url"],
                "collected_at": r["collected_at"],
                "data_source": r["data_source"],
            }
            for r in cur.execute("SELECT * FROM videos ORDER BY view_count DESC").fetchall()
        ],
        "deep_analyses": [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM deep_analyses ORDER BY is_flagship DESC, view_count DESC").fetchall()],
        "monetization_models": [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM monetization_models").fetchall()],
        "production_models": [json.loads(r["data_json"]) for r in cur.execute("SELECT data_json FROM production_models ORDER BY total_hours_per_video ASC").fetchall()],
        "strategy": json.loads(cur.execute("SELECT data_json FROM strategy_recommendations WHERE id = 'main_strategy'").fetchone()["data_json"]),
        "monetization_globals": json.loads(cur.execute("SELECT data_json FROM strategy_recommendations WHERE id = 'monetization_globals'").fetchone()["data_json"]),
        "audit_summary": json.loads(cur.execute("SELECT data_json FROM strategy_recommendations WHERE id = 'audit_summary'").fetchone()["data_json"]),
        "sensitivity_analysis": json.loads(cur.execute("SELECT data_json FROM strategy_recommendations WHERE id = 'sensitivity_analysis'").fetchone()["data_json"]),
        "sources": [dict(r) for r in cur.execute("SELECT * FROM sources ORDER BY id ASC").fetchall()],
    }
    (snap_dir / "db_snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")

    # Automated data integrity assertions
    counts = {}
    for tbl in ("meta_info", "niches", "channels", "videos", "deep_analyses", "monetization_models", "production_models", "strategy_recommendations", "sources"):
        counts[tbl] = cur.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    bad_urls = cur.execute("SELECT COUNT(*) FROM videos WHERE url NOT LIKE 'https://www.youtube.com/%'").fetchone()[0]
    dup_vids = cur.execute("SELECT COUNT(*) FROM (SELECT video_id FROM videos GROUP BY video_id HAVING COUNT(*) > 1)").fetchone()[0]
    ilumesh_row = cur.execute("SELECT audit_status, audit_valid FROM channels WHERE channel_name = 'iLumesh Shorts'").fetchone()

    assert counts["videos"] == 741, f"Expected 741 unique videos, got {counts['videos']}"
    assert counts["channels"] == 195, f"Expected 195 channels, got {counts['channels']}"
    assert counts["niches"] == 23, f"Expected 23 niches, got {counts['niches']}"
    assert dup_vids == 0, f"Found {dup_vids} duplicate video_ids!"
    assert bad_urls == 0, f"Found {bad_urls} non-YouTube URLs!"
    assert ilumesh_row and ilumesh_row["audit_status"] == "excluded_off_topic" and ilumesh_row["audit_valid"] == 0, "iLumesh Shorts must be excluded_off_topic!"

    conn.close()
    print("SQLite DB built & asserted cleanly:", DB_PATH)
    print("Table row counts:", counts)


if __name__ == "__main__":
    main()
