import concurrent.futures
import datetime as dt
import json
import statistics
import subprocess
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_CHANS_DIR = ROOT / "research" / "raw-data" / "channels"
PROCESSED_DIR = ROOT / "research" / "processed-data"
RAW_CHANS_DIR.mkdir(parents=True, exist_ok=True)


def run_ytdlp(args, timeout=45):
    cmd = ["yt-dlp", "--js-runtimes", "node", "--no-warnings", "--ignore-errors"] + args
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    return res.stdout


def fetch_channel_tab(base_url: str, tab: str):
    u = base_url.rstrip("/") + f"/{tab}"
    out = run_ytdlp(["--flat-playlist", "--playlist-end", "20", "--dump-json", u], timeout=45)
    items = []
    for line in out.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            if d.get("id"):
                items.append({
                    "video_id": d.get("id"),
                    "title": d.get("title"),
                    "url": d.get("url") or (f"https://www.youtube.com/shorts/{d.get('id')}" if tab == "shorts" else f"https://www.youtube.com/watch?v={d.get('id')}"),
                    "view_count": d.get("view_count"),
                    "duration_sec": d.get("duration"),
                    "tab": tab,
                })
        except json.JSONDecodeError:
            continue
    return items


def classify_tier(subs):
    if subs is None:
        return "unknown_subs"
    if subs < 1000:
        return "nano_<1k"
    if subs <= 10000:
        return "emerging_1k_10k"
    if subs <= 50000:
        return "small_10k_50k"
    if subs <= 250000:
        return "mid_50k_250k"
    return "established_250k_plus"


def process_channel(ch):
    cid = ch["channel_id"]
    cache_file = RAW_CHANS_DIR / f"{cid}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    base_url = ch["channel_url"] or f"https://www.youtube.com/channel/{cid}"
    videos = fetch_channel_tab(base_url, "videos")
    shorts = []
    if ch["has_shorts"] or len(videos) < 6:
        shorts = fetch_channel_tab(base_url, "shorts")

    # Combine unique recent uploads (prefer /videos, plus /shorts)
    by_id = {}
    for item in videos + shorts:
        if item["video_id"] not in by_id:
            by_id[item["video_id"]] = item
    recent = list(by_id.values())[:25]
    views_list = [r["view_count"] for r in recent if r.get("view_count") is not None]

    subs = ch.get("subscriber_count")
    med = round(statistics.median(views_list), 1) if views_list else None
    mean = round(statistics.mean(views_list), 1) if views_list else None
    mx = max(views_list) if views_list else None
    mn = min(views_list) if views_list else None

    outlier_2x_med = sum(1 for vw in views_list if med and med > 0 and vw >= 2.0 * med and vw >= 10000)
    outlier_2x_subs = sum(1 for vw in views_list if subs and subs > 0 and vw >= 2.0 * subs)
    strong_20k = sum(1 for vw in views_list if vw >= 20000)
    strong_100k = sum(1 for vw in views_list if vw >= 100000)

    if len(views_list) < 3:
        rep = "insufficient_data"
    elif strong_20k >= 3 and ((med and med >= 15000) or outlier_2x_subs >= 3):
        rep = "repeatable_model"
    elif strong_20k >= 2 or (med and med >= 5000 and outlier_2x_med >= 1):
        rep = "moderate_consistency"
    elif mx and mx >= 30000 and (med is not None and med < 5000) and strong_20k <= 1:
        rep = "isolated_viral"
    else:
        rep = "low_traction"

    collected_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = {
        "channel_id": cid,
        "channel_name": ch["channel_name"],
        "channel_url": base_url,
        "channel_handle": ch.get("channel_handle"),
        "primary_niche": ch["primary_niche"],
        "niches_seen": ch["niches_seen"],
        "subscriber_count": subs,
        "channel_tier": classify_tier(subs),
        "recent_sampled_count": len(recent),
        "videos_tab_count": len(videos),
        "shorts_tab_count": len(shorts),
        "median_views": med,
        "mean_views": mean,
        "max_views": mx,
        "min_views": mn,
        "outlier_hits_2x_median": outlier_2x_med,
        "outlier_hits_2x_subs": outlier_2x_subs,
        "strong_hits_20k": strong_20k,
        "strong_hits_100k": strong_100k,
        "repeatability_status": rep,
        "discovered_video_count": ch["discovered_video_count"],
        "best_discovered_views": ch["best_discovered_views"],
        "best_views_to_subs": ch["best_views_to_subs"],
        "recent_videos": recent[:20],
        "collected_at": collected_at,
        "data_source": "youtube_public_ytdlp",
    }
    cache_file.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[CHAN] {ch['channel_name'][:28]:28s} | subs={str(subs):8s} | med={str(med):9s} | hits20k={strong_20k:2d} | {rep}", flush=True)
    return record


def main():
    vids = json.loads((PROCESSED_DIR / "videos_merged.json").read_text(encoding="utf-8"))
    en_vids = [v for v in vids if v.get("is_english_tier1", True) and v.get("channel_id")]

    by_chan = defaultdict(list)
    for v in en_vids:
        by_chan[v["channel_id"]].append(v)

    candidates = []
    for cid, cvids in by_chan.items():
        subs_vals = [x["subscriber_count"] for x in cvids if x.get("subscriber_count") is not None]
        subs = max(subs_vals) if subs_vals else None
        best_v = max((x.get("view_count") or 0) for x in cvids)
        best_ratio = max((x.get("views_to_subs_ratio") or 0) for x in cvids)
        niches_seen = sorted({x["niche_slug"] for x in cvids})
        # Priority score: favor small/emerging 200..50k with real views, plus top niche benchmarks
        is_small_breakout = (subs is not None and 200 <= subs <= 50000 and (best_v >= 15000 or best_ratio >= 2.0))
        is_mid_breakout = (subs is not None and 50000 < subs <= 250000 and best_ratio >= 1.5 and best_v >= 50000)
        candidates.append({
            "channel_id": cid,
            "channel_name": cvids[0].get("channel_name") or cid,
            "channel_url": cvids[0].get("channel_url"),
            "channel_handle": cvids[0].get("channel_handle"),
            "primary_niche": niches_seen[0],
            "niches_seen": niches_seen,
            "subscriber_count": subs,
            "has_shorts": any(x.get("format") == "shorts" for x in cvids),
            "discovered_video_count": len(cvids),
            "best_discovered_views": best_v,
            "best_views_to_subs": best_ratio,
            "priority": (1 if is_small_breakout else (2 if is_mid_breakout else 3)),
        })

    # Select all priority 1 & 2, plus top 2 benchmarks per niche so every niche has >=4 channels
    selected = {}
    for c in candidates:
        if c["priority"] in (1, 2):
            selected[c["channel_id"]] = c

    by_niche_cand = defaultdict(list)
    for c in candidates:
        by_niche_cand[c["primary_niche"]].append(c)

    for slug, clist in by_niche_cand.items():
        clist.sort(key=lambda x: (x["priority"], -(x["best_views_to_subs"] or 0), -(x["best_discovered_views"] or 0)))
        niche_selected = [c for c in clist if c["channel_id"] in selected]
        for c in clist:
            if len(niche_selected) >= 5:
                break
            if c["channel_id"] not in selected:
                selected[c["channel_id"]] = c
                niche_selected.append(c)

    target_list = list(selected.values())
    print(f"Selected {len(target_list)} English Tier-1 channels for history verification...", flush=True)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for res in pool.map(process_channel, target_list):
            if res:
                results.append(res)

    (PROCESSED_DIR / "channels_enriched.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    # Back-propagate channel median & outlier multiplier onto videos_merged.json -> videos_enriched.json
    chan_map = {c["channel_id"]: c for c in results}
    for v in vids:
        ch = chan_map.get(v.get("channel_id"))
        if ch and ch.get("median_views") and ch["median_views"] > 0 and v.get("view_count") is not None:
            v["channel_median_views"] = ch["median_views"]
            v["channel_outlier_multiplier"] = round(v["view_count"] / ch["median_views"], 2)
            v["channel_repeatability"] = ch["repeatability_status"]
        else:
            v["channel_repeatability"] = ch["repeatability_status"] if ch else None

    (PROCESSED_DIR / "videos_enriched.json").write_text(json.dumps(vids, indent=2, ensure_ascii=False), encoding="utf-8")
    rep_cnt = sum(1 for c in results if c["repeatability_status"] == "repeatable_model")
    small_rep = sum(1 for c in results if c["repeatability_status"] == "repeatable_model" and c["channel_tier"] in ("nano_<1k", "emerging_1k_10k", "small_10k_50k"))
    print(f"\nDONE CHANNELS: {len(results)} sampled | repeatable_model={rep_cnt} | small_repeatable(<=50k)={small_rep}", flush=True)


if __name__ == "__main__":
    main()
