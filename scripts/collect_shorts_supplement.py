import concurrent.futures
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_NICHES_DIR = ROOT / "research" / "raw-data" / "niches"
PROCESSED_DIR = ROOT / "research" / "processed-data"
ANCHOR_DATE = dt.datetime(2026, 12, 5, 0, 0, 0, tzinfo=dt.timezone.utc)

HASHTAG_SHORTS = {
    "3d-engineering-explainers": ["engineering3d", "howitworks", "mechanicalengineering"],
    "ai-tech-workflows": ["aitools", "aiautomation", "aiworkflow"],
    "internet-culture-docs": ["internetmystery", "youtubedrama", "internetlore"],
    "business-finance-breakdowns": ["businessbreakdown", "companyhistory", "businesstips"],
    "geography-geopolitics-maps": ["geographyfacts", "mapanimation", "geopolitics"],
    "history-visual-docs": ["historyfacts", "ancienthistory", "historyanimation"],
    "science-physics-simulations": ["physicssimulation", "spacefacts", "scienceanimation"],
    "psychology-behavior-essays": ["psychologyfacts", "humanbehavior", "darkpsychology"],
    "disasters-mysteries-3d": ["aviation", "shipwreck", "unsolvedmystery"],
    "gaming-essays-challenges": ["gamingfacts", "gamedesign", "speedrun"],
    "pop-culture-media-essays": ["moviedetails", "animationbreakdown", "filmanalysis"],
    "visual-facts-scale-shorts": ["sizecomparison", "3danimation", "3dfacts"],
    "animated-storytelling": ["blenderanimation", "animatedstory", "scifianimation"],
    "visual-math-cs-education": ["mathvisualization", "algorithms", "computerscience"],
    "evergreen-news-explainers": ["economics", "supplychain", "worldeconomy"],
    "architecture-megaprojects": ["megaprojects", "architecture3d", "urbandesign"],
    "extreme-survival-scenarios": ["whatif", "survival", "3dsimulation"],
    "cybersecurity-forensics": ["cybersecurity", "ethicalhacking", "infosec"],
    "ai-agent-experiments": ["aiagents", "artificialintelligence", "claudeai"],
    "monte-carlo-simulations": ["simulations", "physicssimulation", "blender3d"],
    "prehistoric-paleo-3d": ["dinosaurs", "paleontology", "prehistoric"],
    "medical-3d-anatomy": ["medicalanimation", "humananatomy", "3danatomy"],
    "military-aerospace-3d": ["fighterjet", "aerospace", "militarytech"],
}


def is_english_title(title: str) -> bool:
    if not title:
        return False
    non_ascii = [ch for ch in title if ord(ch) > 127 and ch.isalpha()]
    return len(non_ascii) < 3


def run_ytdlp(args, timeout=45):
    cmd = ["yt-dlp", "--js-runtimes", "node", "--no-warnings", "--ignore-errors"] + args
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    return res.stdout


def search_hashtag_shorts(tags):
    cands = []
    seen = set()
    for tag in tags:
        url = f"https://www.youtube.com/hashtag/{tag}/shorts"
        out = run_ytdlp(["--flat-playlist", "--playlist-end", "12", "--dump-json", url], timeout=35)
        for line in out.splitlines():
            if not line.strip():
                continue
            try:
                d = json.loads(line)
                vid = d.get("id")
                title = d.get("title") or ""
                if vid and len(vid) == 11 and vid not in seen and is_english_title(title):
                    seen.add(vid)
                    cands.append({"id": vid, "url": d.get("url") or f"https://www.youtube.com/shorts/{vid}", "tag": tag})
            except json.JSONDecodeError:
                continue
        if len(cands) >= 10:
            break
    return cands[:8]


def fetch_batch(ids):
    if not ids:
        return []
    urls = [f"https://www.youtube.com/shorts/{vid}" for vid in ids]
    out = run_ytdlp(["--skip-download", "--dump-json"] + urls, timeout=80)
    recs = []
    for line in out.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            if d.get("id"):
                recs.append(d)
        except json.JSONDecodeError:
            continue
    return recs


def collect_niche_shorts(item):
    slug, tags = item
    p = RAW_NICHES_DIR / f"{slug}.jsonl"
    existing = {}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                v = json.loads(line)
                existing[v["video_id"]] = v

    existing_shorts = sum(1 for v in existing.values() if v.get("format") == "shorts")
    if existing_shorts >= 5:
        print(f"[SKIP SHORTS] {slug}: already {existing_shorts}", flush=True)
        return existing_shorts

    cands = search_hashtag_shorts(tags)
    new_ids = [c["id"] for c in cands if c["id"] not in existing][:6]
    recs = fetch_batch(new_ids)
    collected_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    added = 0
    for d in recs:
        vid = d.get("id")
        if not vid or vid in existing:
            continue
        dur = d.get("duration") or 0
        if dur > 180:
            continue
        ts = d.get("timestamp")
        ud = d.get("upload_date")
        age_days, pub_iso = None, None
        if ts:
            pub_dt = dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc)
            pub_iso = pub_dt.strftime("%Y-%m-%d")
            age_days = max(0.04, round((ANCHOR_DATE - pub_dt).total_seconds() / 86400.0, 2))
        elif ud and len(ud) == 8:
            pub_dt = dt.datetime.strptime(ud, "%Y%m%d").replace(tzinfo=dt.timezone.utc)
            pub_iso = pub_dt.strftime("%Y-%m-%d")
            age_days = max(0.5, round((ANCHOR_DATE - pub_dt).total_seconds() / 86400.0, 2))

        views = d.get("view_count")
        subs = d.get("channel_follower_count")
        title = d.get("title") or ""
        en_ok = is_english_title(title)
        existing[vid] = {
            "video_id": vid,
            "niche_slug": slug,
            "title": title,
            "url": f"https://www.youtube.com/shorts/{vid}",
            "webpage_url": d.get("webpage_url") or f"https://www.youtube.com/shorts/{vid}",
            "channel_name": d.get("channel") or d.get("uploader"),
            "channel_id": d.get("channel_id"),
            "channel_url": d.get("channel_url") or d.get("uploader_url"),
            "channel_handle": d.get("uploader_id"),
            "publication_date": pub_iso,
            "upload_timestamp": ts,
            "age_days": age_days,
            "view_count": views,
            "like_count": d.get("like_count"),
            "comment_count": d.get("comment_count"),
            "subscriber_count": subs,
            "duration_sec": dur,
            "width": d.get("width"),
            "height": d.get("height"),
            "format": "shorts",
            "views_per_day": round(views / age_days, 2) if (views is not None and age_days) else None,
            "views_to_subs_ratio": round(views / subs, 3) if (views is not None and subs and subs > 0) else None,
            "vph": None,
            "vidiq_outlier_score": None,
            "channel_median_views": None,
            "channel_outlier_multiplier": None,
            "thumbnail_url": d.get("thumbnail") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            "categories": d.get("categories") or [],
            "tags": (d.get("tags") or [])[:20],
            "has_captions": bool((d.get("subtitles") or {}).get("en") or (d.get("automatic_captions") or {}).get("en")),
            "live_status": d.get("live_status"),
            "language": d.get("language"),
            "is_english_tier1": en_ok,
            "language_note": "en_verified_heuristic" if en_ok else "non_latin_script_title",
            "discovery_query": f"hashtag:{','.join(tags)}",
            "collected_at": collected_at,
            "data_source": "youtube_public_ytdlp",
        }
        added += 1

    with p.open("w", encoding="utf-8") as f:
        for v in existing.values():
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    print(f"[SHORTS] {slug}: +{added} shorts (total={len(existing)})", flush=True)
    return added


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(collect_niche_shorts, HASHTAG_SHORTS.items()))

    niches_meta = json.loads((PROCESSED_DIR / "niches_meta.json").read_text(encoding="utf-8"))
    all_videos = {}
    for n in niches_meta:
        p = RAW_NICHES_DIR / f"{n['slug']}.jsonl"
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                v = json.loads(line)
                all_videos[f"{v['niche_slug']}::{v['video_id']}"] = v
    merged = list(all_videos.values())
    (PROCESSED_DIR / "videos_merged.json").write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    shorts_total = sum(1 for v in merged if v.get("format") == "shorts")
    en_total = sum(1 for v in merged if v.get("is_english_tier1", True))
    print(f"\nMERGED TOTAL: {len(merged)} rows, {en_total} English Tier-1, {shorts_total} Shorts", flush=True)


if __name__ == "__main__":
    main()
