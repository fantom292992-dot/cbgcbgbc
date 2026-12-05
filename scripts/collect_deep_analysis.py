import concurrent.futures
import json
import re
import subprocess
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VA_DIR = ROOT / "research" / "video-analysis"
TRANS_DIR = VA_DIR / "transcripts"
THUMB_DIR = VA_DIR / "thumbnails"
KEYFRAME_DIR = VA_DIR / "keyframes"
for d in (TRANS_DIR, THUMB_DIR, KEYFRAME_DIR):
    d.mkdir(parents=True, exist_ok=True)


def run_cmd(cmd, timeout=60):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")


def download_thumbnail(video):
    vid = video["video_id"]
    out = THUMB_DIR / f"{vid}.jpg"
    if out.exists() and out.stat().st_size > 1000:
        return True
    for candidate in [
        f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg",
        f"https://i.ytimg.com/vi/{vid}/sddefault.jpg",
        f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        video.get("thumbnail_url"),
    ]:
        if not candidate:
            continue
        try:
            req = urllib.request.Request(candidate, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=12) as r:
                data = r.read()
                if len(data) > 1500:
                    out.write_bytes(data)
                    return True
        except Exception:
            continue
    return False


def parse_vtt_timestamp(ts_str: str) -> float:
    parts = ts_str.strip().split(":")
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    elif len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    return 0.0


def clean_vtt_text(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", "", raw)
    txt = txt.replace("&nbsp;", " ").replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<")
    return " ".join(txt.split()).strip()


def parse_vtt_file(vtt_path: Path, duration_sec):
    text = vtt_path.read_text(encoding="utf-8", errors="replace")
    blocks = re.split(r"\n\s*\n", text)
    cues = []
    seen_lines = []
    for blk in blocks:
        lines = [l.strip() for l in blk.splitlines() if l.strip()]
        ts_idx = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if ts_idx is None:
            continue
        ts_line = lines[ts_idx]
        m = re.match(r"([\d:\.]+)\s*-->\s*([\d:\.]+)", ts_line)
        if not m:
            continue
        start = parse_vtt_timestamp(m.group(1))
        end = parse_vtt_timestamp(m.group(2))
        body_lines = []
        for l in lines[ts_idx + 1:]:
            cl = clean_vtt_text(l)
            if not cl:
                continue
            # YouTube auto-captions often repeat the previous cue line verbatim
            if seen_lines and cl == seen_lines[-1]:
                continue
            body_lines.append(cl)
            seen_lines.append(cl)
        body = " ".join(body_lines).strip()
        if body:
            cues.append({"start": round(start, 2), "end": round(end, 2), "text": body})

    def slice_window(t0, t1):
        parts = [c["text"] for c in cues if c["start"] < t1 and c["end"] > t0]
        return " ".join(parts).strip()

    full_text = " ".join(c["text"] for c in cues).strip()
    words = full_text.split()
    wpm = round(len(words) / (duration_sec / 60.0), 1) if (duration_sec and duration_sec > 0 and words) else None
    return {
        "transcript_status": "available" if cues else "unavailable",
        "cue_count": len(cues),
        "word_count": len(words),
        "words_per_minute": wpm,
        "hook_0_3s": slice_window(0, 3.2),
        "hook_3_5s": slice_window(3.0, 5.5),
        "hook_5_10s": slice_window(5.0, 10.5),
        "hook_10_30s": slice_window(10.0, 30.5),
        "hook_30_60s": slice_window(30.0, 60.5),
        "cues_sample": cues[:60],
        "full_text": full_text[:12000],
    }


def download_transcript(video):
    vid = video["video_id"]
    out_json = TRANS_DIR / f"{vid}.json"
    if out_json.exists():
        return json.loads(out_json.read_text(encoding="utf-8"))

    vtt_base = TRANS_DIR / vid
    cmd = [
        "yt-dlp", "--js-runtimes", "node", "--no-warnings", "--ignore-errors",
        "--skip-download", "--write-subs", "--write-auto-subs",
        "--sub-lang", "en,en-US,en-GB", "--sub-format", "vtt",
        "-o", str(vtt_base),
        f"https://www.youtube.com/watch?v={vid}",
    ]
    run_cmd(cmd, timeout=45)
    vtt_files = sorted(TRANS_DIR.glob(f"{vid}*.vtt"))
    if vtt_files:
        parsed = parse_vtt_file(vtt_files[0], video.get("duration_sec"))
        parsed["video_id"] = vid
        parsed["vtt_file"] = str(vtt_files[0].name)
    else:
        parsed = {
            "video_id": vid,
            "transcript_status": "unavailable",
            "cue_count": 0,
            "word_count": 0,
            "words_per_minute": None,
            "hook_0_3s": "",
            "hook_3_5s": "",
            "hook_5_10s": "",
            "hook_10_30s": "",
            "hook_30_60s": "",
            "cues_sample": [],
            "full_text": "",
        }
    out_json.write_text(json.dumps(parsed, indent=2, ensure_ascii=False), encoding="utf-8")
    return parsed


def extract_keyframe_sheet(video):
    vid = video["video_id"]
    sheet_path = KEYFRAME_DIR / f"{vid}_sheet.jpg"
    if sheet_path.exists() and sheet_path.stat().st_size > 2000:
        return str(sheet_path.name)

    dur = video.get("duration_sec") or 60
    if dur <= 65:
        ts_list = [0, 1, 2, 3, 5, 8, 12, 16, 22, 28, 35, 45]
    else:
        ts_list = [0, 3, 5, 10, 15, 25, 30, 45, 60, 120, 180, 300]
    ts_list = [min(t, max(0, int(dur) - 1)) for t in ts_list]

    # Get direct lowest-bandwidth mp4 video stream url
    res = run_cmd([
        "yt-dlp", "--js-runtimes", "node", "--no-warnings",
        "-f", "worst[ext=mp4][vcodec!=none]/worst[vcodec!=none]",
        "-g", f"https://www.youtube.com/watch?v={vid}"
    ], timeout=40)
    urls = [u.strip() for u in res.stdout.splitlines() if u.strip().startswith("http")]
    if not urls:
        return None
    stream_url = urls[0]

    frames = []
    tmp_dir = KEYFRAME_DIR / f"_tmp_{vid}"
    tmp_dir.mkdir(exist_ok=True)
    for idx, t in enumerate(ts_list):
        f_out = tmp_dir / f"f_{idx:02d}_{t}s.jpg"
        label = f"{t//60}\\:{t%60:02d}"
        run_cmd([
            "ffmpeg", "-y", "-ss", str(t), "-i", stream_url,
            "-frames:v", "1", "-vf", f"scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,drawtext=text='{label}':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.75",
            "-q:v", "3", str(f_out)
        ], timeout=30)
        if f_out.exists() and f_out.stat().st_size > 500:
            frames.append(f_out)

    if len(frames) >= 4:
        # Build 4x3 contact sheet
        run_cmd([
            "ffmpeg", "-y", "-pattern_type", "sequence", "-i", str(tmp_dir / "f_%02d_*.jpg")
        ], timeout=10)
        # Simpler: pass explicit inputs with xstack or tile via concat
        inputs = []
        for f in frames[:12]:
            inputs.extend(["-i", str(f)])
        n = len(frames[:12])
        filter_str = "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1:a=0,tile=4x3[out]"
        run_cmd(["ffmpeg", "-y"] + inputs + ["-filter_complex", filter_str, "-map", "[out]", "-q:v", "3", str(sheet_path)], timeout=30)

    # Cleanup temp frames
    for f in tmp_dir.glob("*"):
        f.unlink(missing_ok=True)
    tmp_dir.rmdir()
    return str(sheet_path.name) if sheet_path.exists() else None


def build_niche_thumb_grid(slug, videos):
    grid_path = THUMB_DIR / f"grid_{slug}.jpg"
    valid = [THUMB_DIR / f"{v['video_id']}.jpg" for v in videos if (THUMB_DIR / f"{v['video_id']}.jpg").exists()]
    if not valid:
        return
    inputs = []
    for p in valid[:10]:
        inputs.extend(["-i", str(p)])
    n = len(valid[:10])
    cols = 5 if n > 5 else n
    rows = 2 if n > 5 else 1
    scales = "".join(f"[{i}:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2[v{i}];" for i in range(n))
    concat = "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,tile={cols}x{rows}[out]"
    run_cmd(["ffmpeg", "-y"] + inputs + ["-filter_complex", scales + concat, "-map", "[out]", "-q:v", "3", str(grid_path)], timeout=30)


def process_one(v):
    thumb_ok = download_thumbnail(v)
    tr = download_transcript(v)
    sheet = extract_keyframe_sheet(v) if v.get("is_flagship_keyframe") else None
    print(f"[DEEP] {v['niche_slug'][:18]:18s} | {v['video_id']} | thumb={thumb_ok} | tr={tr['transcript_status']} ({tr['word_count']}w) | sheet={sheet}", flush=True)
    return {"video_id": v["video_id"], "thumb_ok": thumb_ok, "transcript_status": tr["transcript_status"], "word_count": tr["word_count"], "words_per_minute": tr["words_per_minute"], "sheet": sheet}


def main():
    sel = json.load(open(VA_DIR / "selected_videos.json", encoding="utf-8"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(process_one, sel))

    by_niche = defaultdict(list)
    for v in sel:
        by_niche[v["niche_slug"]].append(v)
    for slug, nv in by_niche.items():
        build_niche_thumb_grid(slug, nv)

    (VA_DIR / "collection_manifest.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    tr_ok = sum(1 for r in results if r["transcript_status"] == "available")
    sh_ok = sum(1 for r in results if r["sheet"])
    print(f"\nDONE COLLECTION: {len(results)} videos | thumbs={sum(1 for r in results if r['thumb_ok'])} | transcripts={tr_ok} | keyframe_sheets={sh_ok}", flush=True)


if __name__ == "__main__":
    main()
