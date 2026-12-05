import concurrent.futures
import datetime as dt
import json
import re
import subprocess
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_NICHES_DIR = ROOT / "research" / "raw-data" / "niches"
PROCESSED_DIR = ROOT / "research" / "processed-data"
ANCHOR_DATE = dt.datetime(2026, 12, 5, 0, 0, 0, tzinfo=dt.timezone.utc)

EXPANSION_NICHES = [
    {
        "slug": "ai-agent-experiments",
        "name": "Autonomous AI Agent & Simulated World Experiments",
        "category": "Technology & AI",
        "queries": [
            ("ai alone simulated island experiment", "EgQIBBAB"),
            ("we put ai agents in simulation", "CAMSBAgEEAE%3D"),
            ("claude gpt autonomous simulation experiment", "EgQIBBAB"),
            ("ai agent simulation #shorts", "EgIYAQ%3D%3D"),
        ],
    },
    {
        "slug": "monte-carlo-simulations",
        "name": "Large-Scale Computational & Physics Simulations",
        "category": "Science & Engineering",
        "queries": [
            ("we simulated 1000 times physics", "EgQIBBAB"),
            ("10000 simulations 3d experiment", "CAMSBAgEEAE%3D"),
            ("satisfying physics simulation explained 3d", "EgQIBBAB"),
            ("physics simulation 1000 times #shorts", "EgIYAQ%3D%3D"),
        ],
    },
    {
        "slug": "prehistoric-paleo-3d",
        "name": "Prehistoric & Paleontology 3D Creature Survival",
        "category": "History & Science",
        "queries": [
            ("prehistoric ocean dinosaur survive 3d", "EgQIBBAB"),
            ("dinosaur 3d documentary paleo", "CAMSBAgEEAE%3D"),
            ("extinct animal size comparison 3d", "EgQIBBAB"),
            ("prehistoric dinosaur 3d #shorts", "EgIYAQ%3D%3D"),
        ],
    },
    {
        "slug": "medical-3d-anatomy",
        "name": "3D Medical, Anatomy & Pathophysiology Animations",
        "category": "Science & Health",
        "queries": [
            ("3d medical animation how disease works", "EgQIBBAB"),
            ("human body 3d animation explained", "CAMSBAgEEAE%3D"),
            ("what happens to your body 3d medical", "EgQIBBAB"),
            ("3d medical anatomy #shorts", "EgIYAQ%3D%3D"),
        ],
    },
    {
        "slug": "military-aerospace-3d",
        "name": "Aerospace, Naval & Defense 3D Cutaways",
        "category": "Engineering",
        "queries": [
            ("fighter jet submarine 3d cutaway animation", "EgQIBBAB"),
            ("how aircraft carrier missile works 3d", "CAMSBAgEEAE%3D"),
            ("aerospace rocket engine 3d breakdown", "EgQIBBAB"),
            ("fighter jet 3d animation #shorts", "EgIYAQ%3D%3D"),
        ],
    },
]

NON_ENGLISH_TOKENS = [
    "hindi", "tamil", "telugu", "urdu", "malayalam", "kannada", "bengali", "marathi",
    "gujarati", "punjabi", "bharat", "pakistan", "bollywood", "kaise", "kyun", "kya",
    "mein", "aur", "kitna", "kamata", "paisa", "kahani", "itihaas",
    "español", "français", "português", "deutsch", "italiano", "turkce", "indonesia",
]


def classify_english_tier1(v: dict):
    title = (v.get("title") or "").strip()
    lang = (v.get("language") or "").lower()
    if lang and not lang.startswith("en") and lang not in ("und", ""):
        return False, f"non_en_lang:{lang}"
    # Check non-Latin script characters (Devanagari, Tamil, Cyrillic, Arabic, CJK, etc.)
    non_ascii_letters = [ch for ch in title if ord(ch) > 127 and ch.isalpha()]
    if len(non_ascii_letters) >= 3:
        return False, "non_latin_script_title"
    low = title.lower()
    words = set(re.findall(r"[a-z]+", low))
    hits = [t for t in NON_ENGLISH_TOKENS if t in words]
    if len(hits) >= 2 or any(tok in words for tok in ("kaise", "kyun", "kitna", "kamata", "kahani", "itihaas")):
        return False, f"non_en_romanized:{','.join(hits[:3])}"
    return True, "en_verified_heuristic"


def run_ytdlp(args, timeout=45):
    cmd = ["yt-dlp", "--js-runtimes", "node", "--no-warnings", "--ignore-errors"] + args
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    return res.stdout


def search_candidates(query: str, sp: str, limit: int = 12):
    q = urllib.parse.quote_plus(query)
    url = f"https://www.youtube.com/results?search_query={q}&sp={sp}"
    out = run_ytdlp(["--flat-playlist", "--playlist-end", str(limit), "--dump-json", url], timeout=40)
    items = []
    for line in out.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            vid = d.get("id")
            if vid and len(vid) == 11:
                items.append({
                    "id": vid,
                    "url": d.get("url") or f"https://www.youtube.com/watch?v={vid}",
                    "query": query,
                    "sp": sp,
                })
        except json.JSONDecodeError:
            continue
    return items


def fetch_batch(ids):
    if not ids:
        return []
    urls = [f"https://www.youtube.com/watch?v={vid}" for vid in ids]
    out = run_ytdlp(["--skip-download", "--dump-json"] + urls, timeout=90)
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


def normalize(d, slug, query_meta, collected_at):
    vid = d.get("id")
    wp = d.get("webpage_url") or f"https://www.youtube.com/watch?v={vid}"
    dur = d.get("duration")
    w, h = d.get("width"), d.get("height")
    flat_u = query_meta.get("url", "")
    is_short = (
        "/shorts/" in flat_u
        or "/shorts/" in wp
        or (dur is not None and dur <= 62 and h and w and h > w)
        or (dur is not None and dur <= 62 and "#shorts" in query_meta.get("query", "").lower())
    )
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
    rec = {
        "video_id": vid,
        "niche_slug": slug,
        "title": d.get("title"),
        "url": f"https://www.youtube.com/shorts/{vid}" if is_short else f"https://www.youtube.com/watch?v={vid}",
        "webpage_url": wp,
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
        "width": w,
        "height": h,
        "format": "shorts" if is_short else "long_form",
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
        "discovery_query": query_meta.get("query"),
        "collected_at": collected_at,
        "data_source": "youtube_public_ytdlp",
    }
    en_ok, note = classify_english_tier1(rec)
    rec["is_english_tier1"] = en_ok
    rec["language_note"] = note
    return rec


def collect_exp_niche(niche):
    slug = niche["slug"]
    out_file = RAW_NICHES_DIR / f"{slug}.jsonl"
    if out_file.exists():
        lines = [l for l in out_file.read_text(encoding="utf-8").splitlines() if l.strip()]
        if len(lines) >= 24:
            print(f"[SKIP] {slug}: {len(lines)} videos", flush=True)
            return len(lines)

    print(f"[START EXP] {slug}", flush=True)
    cands = {}
    for q, sp in niche["queries"]:
        for item in search_candidates(q, sp, limit=12):
            vid = item["id"]
            if vid not in cands:
                cands[vid] = item
        time.sleep(0.3)

    cand_list = list(cands.values())[:36]
    raw = []
    for i in range(0, len(cand_list), 8):
        raw.extend(fetch_batch([c["id"] for c in cand_list[i:i + 8]]))
        time.sleep(0.4)

    collected_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    norms = []
    seen = set()
    for d in raw:
        vid = d.get("id")
        if not vid or vid in seen or d.get("live_status") in ("is_live", "is_upcoming") or (d.get("duration") or 0) > 7200:
            continue
        seen.add(vid)
        norms.append(normalize(d, slug, cands.get(vid, {}), collected_at))

    # Keep recent within 95d + ensure Shorts stay included
    shorts = [v for v in norms if v["format"] == "shorts"][:7]
    longs = [v for v in norms if v["format"] == "long_form" and (v["age_days"] is None or v["age_days"] <= 95)][:24]
    if len(longs) < 20:
        longs = [v for v in norms if v["format"] == "long_form"][:24]
    selected = {v["video_id"]: v for v in (longs + shorts)}.values()

    with out_file.open("w", encoding="utf-8") as f:
        for v in selected:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    print(f"[DONE EXP] {slug}: {len(selected)} videos", flush=True)
    return len(selected)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(collect_exp_niche, EXPANSION_NICHES))

    # Update niches_meta.json and re-classify + merge all 23 niches
    existing_meta = json.loads((PROCESSED_DIR / "niches_meta.json").read_text(encoding="utf-8"))
    by_slug = {n["slug"]: n for n in existing_meta}
    for n in EXPANSION_NICHES:
        by_slug[n["slug"]] = n
    all_meta = list(by_slug.values())
    (PROCESSED_DIR / "niches_meta.json").write_text(json.dumps(all_meta, indent=2, ensure_ascii=False), encoding="utf-8")

    merged = {}
    for n in all_meta:
        p = RAW_NICHES_DIR / f"{n['slug']}.jsonl"
        if not p.exists():
            continue
        updated_lines = []
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            v = json.loads(line)
            en_ok, note = classify_english_tier1(v)
            v["is_english_tier1"] = en_ok
            v["language_note"] = note
            updated_lines.append(json.dumps(v, ensure_ascii=False))
            merged[f"{v['niche_slug']}::{v['video_id']}"] = v
        p.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")

    merged_list = list(merged.values())
    (PROCESSED_DIR / "videos_merged.json").write_text(json.dumps(merged_list, indent=2, ensure_ascii=False), encoding="utf-8")
    en_cnt = sum(1 for v in merged_list if v["is_english_tier1"])
    sh_cnt = sum(1 for v in merged_list if v["format"] == "shorts")
    uniq_v = len({v["video_id"] for v in merged_list})
    uniq_c = len({v["channel_id"] for v in merged_list if v.get("channel_id")})
    print(f"\nALL 23 NICHES MERGED: {len(merged_list)} rows ({en_cnt} English Tier-1, {sh_cnt} Shorts), {uniq_v} unique videos, {uniq_c} unique channels", flush=True)


if __name__ == "__main__":
    main()
