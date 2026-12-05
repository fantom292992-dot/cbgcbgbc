import concurrent.futures
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "research" / "processed-data"


def parse_sub_str(s: str):
    m = re.search(r"([\d\.]+)\s*([KMB])?\s*subscribers?", s, re.I)
    if not m:
        return None
    val = float(m.group(1))
    suf = (m.group(2) or "").upper()
    mult = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suf, 1)
    return int(round(val * mult))


def fetch_real_subs(cid: str):
    url = f"https://www.youtube.com/channel/{cid}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept-Language": "en-US,en;q=0.9"})
        html = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", "ignore")
        # Prefer explicit header metadata content string
        matches = re.findall(r'"content":"([^"]*?\d[^"]*?subscribers?)"', html)
        for m in matches:
            # Skip secondary/featured channels if multiple exist; first one on /channel/<id> is usually channel header
            val = parse_sub_str(m)
            if val is not None:
                return val, m
        m2 = re.search(r'"subscriberCountText":\{"simpleText":"([^"]+)"\}', html)
        if m2:
            val = parse_sub_str(m2.group(1))
            if val is not None:
                return val, m2.group(1)
    except Exception:
        pass
    return None, None


def main():
    chans = json.load(open(PROCESSED_DIR / "channels_enriched.json", encoding="utf-8"))
    vids = json.load(open(PROCESSED_DIR / "videos_enriched.json", encoding="utf-8"))

    # Verify all channels in channels_enriched (195 channels takes ~15s at 8 workers)
    cids = [c["channel_id"] for c in chans if c.get("channel_id")]
    real_map = {}

    def worker(cid):
        return cid, fetch_real_subs(cid)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for cid, (val, raw) in pool.map(worker, cids):
            if val is not None:
                real_map[cid] = (val, raw)

    fixed_chans = 0
    for c in chans:
        cid = c["channel_id"]
        if cid in real_map:
            new_sub, raw = real_map[cid]
            old_sub = c.get("subscriber_count")
            if old_sub != new_sub:
                print(f"[FIX CHAN] {c['channel_name'][:25]:25s} | old={str(old_sub):8s} -> real={new_sub:9d} ({raw})")
                c["subscriber_count_ytdlp_raw"] = old_sub
                c["subscriber_count"] = new_sub
                if new_sub < 1000:
                    c["channel_tier"] = "nano_<1k"
                elif new_sub <= 10000:
                    c["channel_tier"] = "emerging_1k_10k"
                elif new_sub <= 50000:
                    c["channel_tier"] = "small_10k_50k"
                elif new_sub <= 250000:
                    c["channel_tier"] = "mid_50k_250k"
                else:
                    c["channel_tier"] = "established_250k_plus"
                # Recalculate outlier_hits_2x_subs
                rvs = [rv.get("view_count") for rv in c.get("recent_videos", []) if rv.get("view_count") is not None]
                c["outlier_hits_2x_subs"] = sum(1 for vw in rvs if new_sub > 0 and vw >= 2.0 * new_sub)
                if c.get("best_discovered_views") is not None and new_sub > 0:
                    c["best_views_to_subs"] = round(c["best_discovered_views"] / new_sub, 3)
                fixed_chans += 1

    fixed_vids = 0
    for v in vids:
        cid = v.get("channel_id")
        if cid in real_map:
            new_sub, _ = real_map[cid]
            if v.get("subscriber_count") != new_sub:
                v["subscriber_count"] = new_sub
                if v.get("view_count") is not None and new_sub > 0:
                    v["views_to_subs_ratio"] = round(v["view_count"] / new_sub, 3)
                fixed_vids += 1

    (PROCESSED_DIR / "channels_enriched.json").write_text(json.dumps(chans, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROCESSED_DIR / "videos_enriched.json").write_text(json.dumps(vids, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nVERIFIED {len(real_map)}/{len(cids)} channels | fixed {fixed_chans} channel records and {fixed_vids} video records.")


if __name__ == "__main__":
    main()
