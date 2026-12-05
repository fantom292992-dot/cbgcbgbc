import concurrent.futures
import json
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "research" / "processed-data"

BIDI_RE = re.compile(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]")


def clean_text(s: str) -> str:
    return BIDI_RE.sub("", s)


def parse_sub_str(s: str):
    s = clean_text(s)
    m = re.search(r"([\d\.]+)\s*([KMB])?\s*subscribers?", s, re.I)
    if m:
        val = float(m.group(1))
        suf = (m.group(2) or "").upper()
        mult = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suf, 1)
        return int(round(val * mult))
    m2 = re.search(r"([\d\.]+)\s*(thousand|million|billion)\s*subscribers?", s, re.I)
    if m2:
        val = float(m2.group(1))
        suf = m2.group(2).lower()
        mult = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}.get(suf, 1)
        return int(round(val * mult))
    return None


def fetch_real_subs(cid: str):
    url = f"https://www.youtube.com/channel/{cid}"
    for attempt in range(2):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Accept-Language": "en-US,en;q=0.9",
                },
            )
            html = urllib.request.urlopen(req, timeout=16).read().decode("utf-8", "ignore")
            html_clean = clean_text(html)
            # 1. Exact channel header metadataParts text
            for pat in [
                r'"metadataParts":\[\{"text":\{"content":"([^"]*?subscribers?)"\}',
                r'"content":"([^"]*?\d[^"]*?subscribers?)"',
                r'"subscriberCountText":\{"simpleText":"([^"]+)"\}',
                r'"accessibilityLabel":"([^"]*?\d[^"]*?subscribers?)[^"]*"',
            ]:
                for m in re.findall(pat, html_clean):
                    val = parse_sub_str(m)
                    if val is not None:
                        return val, m
            time.sleep(0.5)
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    return None, None


def main():
    chans = json.loads((PROCESSED_DIR / "channels_enriched.json").read_text(encoding="utf-8"))
    vids = json.loads((PROCESSED_DIR / "videos_enriched.json").read_text(encoding="utf-8"))

    target_cids = {}
    # 1. All English video channels where subs is None or < 5000 and views >= 25000
    for v in vids:
        cid = v.get("channel_id")
        if not cid:
            continue
        subs = v.get("subscriber_count")
        views = v.get("view_count") or 0
        if v.get("is_english_tier1", True) and views >= 25000 and (subs is None or subs < 5000):
            target_cids[cid] = {
                "channel_id": cid,
                "channel_name": v.get("channel_name"),
                "old_subs": subs,
                "reason": "english_low_sub_high_views",
            }

    # 2. All sampled channels with subs < 25000 or missing subs
    for c in chans:
        cid = c.get("channel_id")
        if not cid:
            continue
        subs = c.get("subscriber_count")
        if subs is None or subs < 25000:
            if cid not in target_cids:
                target_cids[cid] = {
                    "channel_id": cid,
                    "channel_name": c.get("channel_name"),
                    "old_subs": subs,
                    "reason": "sampled_under_25k_reverify",
                }

    print(f"Checking {len(target_cids)} candidate channels via en-US channel headers...", flush=True)
    patch = {}

    def worker(item):
        cid, meta = item
        val, raw = fetch_real_subs(cid)
        return cid, meta, val, raw

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for cid, meta, val, raw in pool.map(worker, target_cids.items()):
            old = meta["old_subs"]
            changed = val is not None and val != old
            major_bug = bool(changed and old and (val / max(1, old) > 3.0))
            patch[cid] = {
                "channel_id": cid,
                "channel_name": meta["channel_name"],
                "old_subscriber_count": old,
                "verified_subscriber_count": val,
                "raw_header": raw,
                "changed": changed,
                "major_ua_locale_bug": major_bug,
                "reason": meta["reason"],
            }
            if major_bug or (changed and old is None):
                print(
                    f"[MAJOR FIX] {str(meta['channel_name'])[:28]:28s} | {str(old):>7s} -> {val:>9d} ({raw})",
                    flush=True,
                )

    out_path = PROCESSED_DIR / "verified_subs_patch.json"
    out_path.write_text(json.dumps(patch, indent=2, ensure_ascii=False), encoding="utf-8")
    changed_cnt = sum(1 for x in patch.values() if x["changed"])
    verified_cnt = sum(1 for x in patch.values() if x["verified_subscriber_count"] is not None)
    major_cnt = sum(1 for x in patch.values() if x["major_ua_locale_bug"])
    print(f"\nSaved {out_path} | verified={verified_cnt}/{len(patch)} | changed={changed_cnt} | major_ua_bugs={major_cnt}")


if __name__ == "__main__":
    main()
