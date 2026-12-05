import concurrent.futures
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_NICHES_DIR = ROOT / "research" / "raw-data" / "niches"
PROCESSED_DIR = ROOT / "research" / "processed-data"
RAW_NICHES_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

ANCHOR_DATE = dt.datetime(2026, 12, 5, 0, 0, 0, tzinfo=dt.timezone.utc)
CUTOFF_90D = ANCHOR_DATE - dt.timedelta(days=95)

NICHES = [
    {
        "slug": "3d-engineering-explainers",
        "name": "3D Engineering & Industrial Explainers",
        "category": "Engineering",
        "queries": [
            ("how it works 3d animation engineering", "EgQIBBAB"),
            ("3d animation machine explained", "CAMSBAgEEAE%3D"),
            ("blender engineering breakdown", "EgQIBBAB"),
            ("engineering 3d animation #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "ai-tech-workflows",
        "name": "Practical AI Workflows & Tech Breakdowns",
        "category": "Technology & AI",
        "queries": [
            ("ai workflow automation explained", "EgQIBBAB"),
            ("new ai tool breakdown", "CAMSBAgEEAE%3D"),
            ("ai coding agent documentary", "EgQIBBAB"),
            ("ai tech workflow #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "internet-culture-docs",
        "name": "Internet Culture & Creator Documentaries",
        "category": "Documentary",
        "queries": [
            ("internet documentary rise and fall", "EgQIBBAB"),
            ("internet rabbit hole documentary", "CAMSBAgEEAE%3D"),
            ("youtube controversy video essay", "EgQIBBAB"),
            ("internet mystery documentary #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "business-finance-breakdowns",
        "name": "Business, Corporate & Finance Breakdowns",
        "category": "Business & Finance",
        "queries": [
            ("why company failed business documentary", "EgQIBBAB"),
            ("business case study economics explained", "CAMSBAgEEAE%3D"),
            ("how company makes money breakdown", "EgQIBBAB"),
            ("finance business breakdown #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "geography-geopolitics-maps",
        "name": "Animated Map Geography & Geopolitics",
        "category": "Geography",
        "queries": [
            ("geography explained animated map", "EgQIBBAB"),
            ("why borders are weird geopolitics", "CAMSBAgEEAE%3D"),
            ("trade route geography documentary", "EgQIBBAB"),
            ("geography map facts #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "history-visual-docs",
        "name": "Visual & Animated History Documentaries",
        "category": "History",
        "queries": [
            ("untold history documentary animated", "EgQIBBAB"),
            ("ancient history 3d documentary", "CAMSBAgEEAE%3D"),
            ("historical story explained animation", "EgQIBBAB"),
            ("history facts 3d animation #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "science-physics-simulations",
        "name": "Visual Science & Physics Simulations",
        "category": "Science",
        "queries": [
            ("physics simulation explained 3d", "EgQIBBAB"),
            ("space science documentary visualization", "CAMSBAgEEAE%3D"),
            ("quantum physics biology animation", "EgQIBBAB"),
            ("science simulation 3d #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "psychology-behavior-essays",
        "name": "Psychology & Human Behavior Essays",
        "category": "Psychology",
        "queries": [
            ("psychology documentary human behavior", "EgQIBBAB"),
            ("cognitive bias dark psychology explained", "CAMSBAgEEAE%3D"),
            ("behavioral psychology video essay", "EgQIBBAB"),
            ("psychology facts animated #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "disasters-mysteries-3d",
        "name": "3D Disaster Reconstructions & Mysteries",
        "category": "Mysteries",
        "queries": [
            ("3d reconstruction disaster documentary", "EgQIBBAB"),
            ("aviation maritime mystery explained 3d", "CAMSBAgEEAE%3D"),
            ("engineering disaster breakdown animation", "EgQIBBAB"),
            ("disaster 3d simulation #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "gaming-essays-challenges",
        "name": "Gaming Documentaries & Deep Mechanics Essays",
        "category": "Gaming",
        "queries": [
            ("gaming documentary video essay", "EgQIBBAB"),
            ("how game broke speedrun documentary", "CAMSBAgEEAE%3D"),
            ("game design mechanics deep dive", "EgQIBBAB"),
            ("gaming facts documentary #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "pop-culture-media-essays",
        "name": "Pop Culture, Film & Animation Essays",
        "category": "Pop Culture",
        "queries": [
            ("animation film video essay breakdown", "EgQIBBAB"),
            ("why movie design works video essay", "CAMSBAgEEAE%3D"),
            ("pop culture media analysis documentary", "EgQIBBAB"),
            ("movie animation detail #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "visual-facts-scale-shorts",
        "name": "3D Scale Comparisons & Visual Facts",
        "category": "Interesting Facts",
        "queries": [
            ("3d size comparison scale animation", "EgQIBBAB"),
            ("3d animation facts explained", "CAMSBAgEEAE%3D"),
            ("what happens inside human body 3d", "EgQIBBAB"),
            ("3d facts animation #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "animated-storytelling",
        "name": "Stylized Animated Storytelling & Tales",
        "category": "Animation & Storytelling",
        "queries": [
            ("animated short story horror sci fi", "EgQIBBAB"),
            ("3d blender animated story narrative", "CAMSBAgEEAE%3D"),
            ("2d animated storytelling documentary", "EgQIBBAB"),
            ("animated story #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "visual-math-cs-education",
        "name": "Visual Math, Algorithms & CS Education",
        "category": "Education",
        "queries": [
            ("visual math algorithm explained animation", "EgQIBBAB"),
            ("computer science simulation manim", "CAMSBAgEEAE%3D"),
            ("how computers work 3d visualization", "EgQIBBAB"),
            ("math visualization #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "evergreen-news-explainers",
        "name": "Evergreen News-Hook & Macro Explainers",
        "category": "Evergreen News",
        "queries": [
            ("supply chain energy crisis explained", "EgQIBBAB"),
            ("housing economy infrastructure documentary", "CAMSBAgEEAE%3D"),
            ("why this industry is changing breakdown", "EgQIBBAB"),
            ("world economy explained #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "architecture-megaprojects",
        "name": "Architecture, Urbanism & Megaprojects",
        "category": "Engineering & Design",
        "queries": [
            ("megaproject engineering architecture documentary", "EgQIBBAB"),
            ("urban design city planning explained", "CAMSBAgEEAE%3D"),
            ("impossible building 3d architecture", "EgQIBBAB"),
            ("architecture 3d explained #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "extreme-survival-scenarios",
        "name": "Extreme Survival & What-If 3D Scenarios",
        "category": "Entertainment & Science",
        "queries": [
            ("how long would you survive 3d simulation", "EgQIBBAB"),
            ("what if scenario 3d animation", "CAMSBAgEEAE%3D"),
            ("could you survive extreme simulation", "EgQIBBAB"),
            ("what if survival 3d #shorts", "EgQIBBAB"),
        ],
    },
    {
        "slug": "cybersecurity-forensics",
        "name": "Cybersecurity, Hacking & Digital Forensics",
        "category": "Technology & Mystery",
        "queries": [
            ("cybersecurity hack breakdown documentary", "EgQIBBAB"),
            ("how hackers stole digital forensics", "CAMSBAgEEAE%3D"),
            ("scam investigation malware explained", "EgQIBBAB"),
            ("hacking cybersecurity explained #shorts", "EgQIBBAB"),
        ],
    },
]


def run_ytdlp(args, timeout=45):
    cmd = ["yt-dlp", "--js-runtimes", "node", "--no-warnings", "--ignore-errors"] + args
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    return res.stdout, res.stderr, res.returncode


def search_candidates(query: str, sp: str, limit: int = 12):
    q = urllib.parse.quote_plus(query)
    url = f"https://www.youtube.com/results?search_query={q}&sp={sp}"
    stdout, _, _ = run_ytdlp(["--flat-playlist", "--playlist-end", str(limit), "--dump-json", url], timeout=40)
    items = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
            vid = d.get("id")
            if vid and len(vid) == 11:
                items.append({
                    "id": vid,
                    "url": d.get("url") or f"https://www.youtube.com/watch?v={vid}",
                    "flat_title": d.get("title"),
                    "flat_duration": d.get("duration"),
                    "query": query,
                    "sp": sp,
                })
        except json.JSONDecodeError:
            continue
    return items


def fetch_video_batch(urls):
    if not urls:
        return []
    stdout, _, _ = run_ytdlp(["--skip-download", "--dump-json"] + urls, timeout=90)
    records = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
            if d.get("id"):
                records.append(d)
        except json.JSONDecodeError:
            continue
    return records


def normalize_video(d, niche_slug: str, query_meta: dict, collected_at: str):
    vid = d.get("id")
    webpage_url = d.get("webpage_url") or f"https://www.youtube.com/watch?v={vid}"
    duration = d.get("duration")
    width = d.get("width")
    height = d.get("height")
    flat_url = query_meta.get("url", "")
    is_short = False
    if "/shorts/" in flat_url or "/shorts/" in webpage_url:
        is_short = True
    elif duration is not None and duration <= 62 and height and width and height > width:
        is_short = True
    elif duration is not None and duration <= 60 and ("#shorts" in (d.get("title") or "").lower() or "#shorts" in query_meta.get("query", "").lower()):
        is_short = True

    upload_date = d.get("upload_date")  # YYYYMMDD
    ts = d.get("timestamp")
    age_days = None
    pub_iso = None
    if ts:
        pub_dt = dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc)
        pub_iso = pub_dt.strftime("%Y-%m-%d")
        age_days = max(0.04, round((ANCHOR_DATE - pub_dt).total_seconds() / 86400.0, 2))
    elif upload_date and len(upload_date) == 8:
        pub_dt = dt.datetime.strptime(upload_date, "%Y%m%d").replace(tzinfo=dt.timezone.utc)
        pub_iso = pub_dt.strftime("%Y-%m-%d")
        age_days = max(0.5, round((ANCHOR_DATE - pub_dt).total_seconds() / 86400.0, 2))

    views = d.get("view_count")
    subs = d.get("channel_follower_count")
    views_per_day = round(views / age_days, 2) if (views is not None and age_days) else None
    views_to_subs = round(views / subs, 3) if (views is not None and subs and subs > 0) else None

    thumbs = d.get("thumbnails") or []
    best_thumb = d.get("thumbnail") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    for t in reversed(thumbs):
        if t.get("url") and "vi/" in t.get("url"):
            best_thumb = t["url"]
            break

    return {
        "video_id": vid,
        "niche_slug": niche_slug,
        "title": d.get("title"),
        "url": f"https://www.youtube.com/shorts/{vid}" if is_short else f"https://www.youtube.com/watch?v={vid}",
        "webpage_url": webpage_url,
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
        "duration_sec": duration,
        "width": width,
        "height": height,
        "format": "shorts" if is_short else "long_form",
        "views_per_day": views_per_day,
        "views_to_subs_ratio": views_to_subs,
        "vph": None,
        "vidiq_outlier_score": None,
        "channel_median_views": None,
        "channel_outlier_multiplier": None,
        "thumbnail_url": best_thumb,
        "categories": d.get("categories") or [],
        "tags": (d.get("tags") or [])[:20],
        "has_captions": bool((d.get("subtitles") or {}).get("en") or (d.get("automatic_captions") or {}).get("en")),
        "live_status": d.get("live_status"),
        "language": d.get("language"),
        "discovery_query": query_meta.get("query"),
        "collected_at": collected_at,
        "data_source": "youtube_public_ytdlp",
    }


def collect_niche(niche):
    slug = niche["slug"]
    out_file = RAW_NICHES_DIR / f"{slug}.jsonl"
    if out_file.exists():
        existing_lines = [l for l in out_file.read_text(encoding="utf-8").splitlines() if l.strip()]
        if len(existing_lines) >= 20:
            print(f"[SKIP] {slug}: already has {len(existing_lines)} videos", flush=True)
            return len(existing_lines)

    print(f"[START] {slug}", flush=True)
    candidates = {}
    for query, sp in niche["queries"]:
        try:
            found = search_candidates(query, sp, limit=11)
            for item in found:
                vid = item["id"]
                if vid not in candidates:
                    candidates[vid] = item
                elif "/shorts/" in item.get("url", "") and "/shorts/" not in candidates[vid].get("url", ""):
                    candidates[vid] = item
        except Exception as e:
            print(f"  [WARN] search error {slug} / {query}: {e}", flush=True)
        time.sleep(0.35)

    # Take up to 32 candidates, fetch metadata in batches of 8, keep best 25 non-live within ~90d (or top if needed)
    cand_list = list(candidates.values())[:34]
    raw_records = []
    for i in range(0, len(cand_list), 8):
        batch = cand_list[i:i + 8]
        urls = [f"https://www.youtube.com/watch?v={c['id']}" for c in batch]
        try:
            recs = fetch_video_batch(urls)
            raw_records.extend(recs)
        except Exception as e:
            print(f"  [WARN] batch error {slug}: {e}", flush=True)
        time.sleep(0.5)

    collected_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    normalized = []
    seen = set()
    for d in raw_records:
        vid = d.get("id")
        if not vid or vid in seen:
            continue
        if d.get("live_status") in ("is_live", "is_upcoming"):
            continue
        dur = d.get("duration") or 0
        if dur > 7200:
            continue
        seen.add(vid)
        norm = normalize_video(d, slug, candidates.get(vid, {}), collected_at)
        normalized.append(norm)

    # Prioritize last 90 days, keeping mix of long_form and shorts
    recent = [v for v in normalized if v["age_days"] is not None and v["age_days"] <= 95]
    older = [v for v in normalized if v["age_days"] is None or v["age_days"] > 95]
    selected = recent[:28]
    if len(selected) < 22:
        selected.extend(older[: 24 - len(selected)])

    with out_file.open("w", encoding="utf-8") as f:
        for v in selected:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")

    shorts_cnt = sum(1 for v in selected if v["format"] == "shorts")
    small_cnt = sum(1 for v in selected if v["subscriber_count"] is not None and 500 <= v["subscriber_count"] <= 50000)
    print(f"[DONE] {slug}: {len(selected)} videos (shorts={shorts_cnt}, small_500_50k={small_cnt})", flush=True)
    return len(selected)


def main():
    total = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(collect_niche, n): n["slug"] for n in NICHES}
        for fut in concurrent.futures.as_completed(futures):
            slug = futures[fut]
            try:
                total += fut.result()
            except Exception as e:
                print(f"[ERR] {slug}: {e}", flush=True)

    # Merge all into processed-data/videos_raw_merged.json
    all_videos = {}
    for n in NICHES:
        p = RAW_NICHES_DIR / f"{n['slug']}.jsonl"
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            v = json.loads(line)
            # Keep unique per niche+video_id; deduplicate global later if needed
            key = f"{v['niche_slug']}::{v['video_id']}"
            all_videos[key] = v

    merged_list = list(all_videos.values())
    unique_ids = len({v["video_id"] for v in merged_list})
    unique_channels = len({v["channel_id"] for v in merged_list if v.get("channel_id")})
    (PROCESSED_DIR / "niches_meta.json").write_text(json.dumps(NICHES, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROCESSED_DIR / "videos_merged.json").write_text(json.dumps(merged_list, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSUMMARY: {len(merged_list)} niche-video entries, {unique_ids} unique videos, {unique_channels} unique channels", flush=True)


if __name__ == "__main__":
    main()
