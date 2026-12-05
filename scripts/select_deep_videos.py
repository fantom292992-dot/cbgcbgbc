import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "research" / "processed-data"
VIDEO_ANALYSIS_DIR = ROOT / "research" / "video-analysis"
VIDEO_ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

TARGETS = {
    "extreme-survival-scenarios": 10,
    "prehistoric-paleo-3d": 10,
    "internet-culture-docs": 10,
    "animated-storytelling": 10,
    "history-visual-docs": 10,
    "3d-engineering-explainers": 5,
    "monte-carlo-simulations": 5,
}


def score_candidate(v, chan_map):
    subs = v.get("subscriber_count")
    views = v.get("view_count") or 0
    ratio = v.get("views_to_subs_ratio") or 0
    cid = v.get("channel_id")
    ch = chan_map.get(cid, {})
    rep = ch.get("repeatability_status")
    age = v.get("age_days") or 999

    s = 0.0
    if rep == "repeatable_model":
        s += 50
    elif rep == "moderate_consistency":
        s += 25
    if subs is not None and 200 <= subs <= 50000:
        s += 40
    elif subs is not None and subs <= 150000:
        s += 20
    if views >= 20000:
        s += 20
    if views >= 100000:
        s += 15
    if age <= 35:
        s += 15
    if v.get("has_captions"):
        s += 10
    s += min(30, ratio * 0.2)
    return s


EXCLUDE_SUBSTR = (
    "how to make", "claude makes", "claude edited", "opus 5.5", "gpt 6",
    "spider-man", "from one prompt", "into animated short",
)
EXCLUDE_CHANNELS = {"Just Scoopz", "Flashloop Twins", "Money Mastery Hub", "BEYOND GRID", "Theory Guy", "Mr omi"}


def main():
    vids = json.load(open(PROCESSED_DIR / "videos_enriched.json", encoding="utf-8"))
    chans = {c["channel_id"]: c for c in json.load(open(PROCESSED_DIR / "channels_enriched.json", encoding="utf-8"))}

    by_niche = defaultdict(list)
    for v in vids:
        tlow = (v.get("title") or "").lower()
        cname = v.get("channel_name") or ""
        if any(bad in tlow for bad in EXCLUDE_SUBSTR) or cname in EXCLUDE_CHANNELS:
            continue
        if v.get("is_english_tier1", True) and v["niche_slug"] in TARGETS and (v.get("view_count") or 0) >= 2000:
            by_niche[v["niche_slug"]].append(v)

    selected = []
    seen_ids = set()
    flagships = []

    for slug, quota in TARGETS.items():
        pool = by_niche[slug]
        pool.sort(key=lambda v: score_candidate(v, chans), reverse=True)

        # Ensure diversity: max 2 per channel, at least 2 Shorts where available (except long-form heavy docs), rest long-form
        picked = []
        chan_counts = defaultdict(int)
        shorts_pool = [v for v in pool if v["format"] == "shorts"]
        long_pool = [v for v in pool if v["format"] == "long_form"]

        # First pick long-form leaders/small repeatable (aim 7-8 LF for quota=10, 4 LF for quota=5)
        lf_target = quota - 2 if quota == 10 else quota - 1
        for v in long_pool:
            if len(picked) >= lf_target:
                break
            vid = v["video_id"]
            cid = v.get("channel_id") or vid
            if vid in seen_ids or chan_counts[cid] >= 2:
                continue
            picked.append(v)
            seen_ids.add(vid)
            chan_counts[cid] += 1

        # Pick Shorts for hybrid comparison
        for v in shorts_pool:
            if len(picked) >= quota:
                break
            vid = v["video_id"]
            cid = v.get("channel_id") or vid
            if vid in seen_ids or chan_counts[cid] >= 2:
                continue
            picked.append(v)
            seen_ids.add(vid)
            chan_counts[cid] += 1

        # Top up if needed from remaining pool
        for v in pool:
            if len(picked) >= quota:
                break
            vid = v["video_id"]
            cid = v.get("channel_id") or vid
            if vid in seen_ids or chan_counts[cid] >= 2:
                continue
            picked.append(v)
            seen_ids.add(vid)
            chan_counts[cid] += 1

        # Mark top 3 (for quota=10) or top 2 (for 3d-eng) / top 1 (for monte-carlo) as keyframe + vidIQ flagships
        flag_n = 3 if quota == 10 else (2 if slug == "3d-engineering-explainers" else 1)
        for i, v in enumerate(picked):
            v_copy = dict(v)
            v_copy["is_flagship_keyframe"] = i < flag_n
            selected.append(v_copy)
            if i < flag_n:
                flagships.append(v_copy)

        print(f"{slug:30s}: selected {len(picked)} (LF={sum(1 for x in picked if x['format']=='long_form')}, SH={sum(1 for x in picked if x['format']=='shorts')}, flagships={flag_n})")

    (VIDEO_ANALYSIS_DIR / "selected_videos.json").write_text(json.dumps(selected, indent=2, ensure_ascii=False), encoding="utf-8")
    (VIDEO_ANALYSIS_DIR / "flagship_videos.json").write_text(json.dumps(flagships, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nTotal selected: {len(selected)} | Flagships (keyframe + vidIQ): {len(flagships)}")


if __name__ == "__main__":
    main()
