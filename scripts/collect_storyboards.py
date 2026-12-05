import concurrent.futures
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VA_DIR = ROOT / "research" / "video-analysis"
KEYFRAME_DIR = VA_DIR / "keyframes"
KEYFRAME_DIR.mkdir(parents=True, exist_ok=True)


def run_cmd(cmd, timeout=45):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")


def fetch_storyboard_sheet(video):
    vid = video["video_id"]
    out_sheet = KEYFRAME_DIR / f"{vid}_sheet.jpg"
    if out_sheet.exists() and out_sheet.stat().st_size > 3000:
        return {"video_id": vid, "sheet": out_sheet.name, "status": "cached"}

    res = run_cmd([
        "yt-dlp", "--js-runtimes", "node", "--no-warnings",
        "--skip-download", "--dump-json", f"https://www.youtube.com/watch?v={vid}"
    ], timeout=45)
    if not res.stdout.strip():
        return {"video_id": vid, "sheet": None, "status": "no_metadata"}

    try:
        d = json.loads(res.stdout.splitlines()[0])
    except Exception:
        return {"video_id": vid, "sheet": None, "status": "json_err"}

    fmts = d.get("formats") or []
    sb = next((f for f in fmts if f.get("format_id") == "sb0"), None)
    if not sb:
        sb = next((f for f in fmts if (f.get("format_id") or "").startswith("sb")), None)
    if not sb or not sb.get("fragments"):
        return {"video_id": vid, "sheet": None, "status": "no_storyboard"}

    frags = sb["fragments"][:2]  # M0 and M1 (covering first ~1-3 minutes depending on duration)
    tmp_files = []
    for i, frag in enumerate(frags):
        u = frag.get("url")
        if not u:
            continue
        tmp = KEYFRAME_DIR / f"_tmp_{vid}_{i}.jpg"
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                data = r.read()
                if len(data) > 1500:
                    tmp.write_bytes(data)
                    tmp_files.append(tmp)
        except Exception:
            continue

    if len(tmp_files) == 2:
        run_cmd([
            "ffmpeg", "-y", "-i", str(tmp_files[0]), "-i", str(tmp_files[1]),
            "-filter_complex", "[0:v][1:v]vstack=inputs=2[out]", "-map", "[out]", "-q:v", "3", str(out_sheet)
        ], timeout=25)
    elif len(tmp_files) == 1:
        out_sheet.write_bytes(tmp_files[0].read_bytes())

    for tf in tmp_files:
        tf.unlink(missing_ok=True)

    if out_sheet.exists() and out_sheet.stat().st_size > 2000:
        rows = sb.get("rows")
        cols = sb.get("columns")
        total_dur = round(sum(f.get("duration") or 0 for f in frags), 1)
        print(f"[SB] {vid} | {len(tmp_files)} sheets | {cols}x{rows} | covered={total_dur}s -> {out_sheet.name}", flush=True)
        return {
            "video_id": vid,
            "sheet": out_sheet.name,
            "status": "ok",
            "format_id": sb.get("format_id"),
            "width": sb.get("width"),
            "height": sb.get("height"),
            "rows": rows,
            "columns": cols,
            "sheets_stacked": len(tmp_files),
            "total_covered_sec": total_dur,
        }
    return {"video_id": vid, "sheet": None, "status": "save_failed"}


def main():
    flagships = json.load(open(VA_DIR / "flagship_videos.json", encoding="utf-8"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        meta = list(pool.map(fetch_storyboard_sheet, flagships))
    (VA_DIR / "keyframes_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    ok = sum(1 for m in meta if m.get("sheet"))
    print(f"\nDONE STORYBOARDS: {ok}/{len(flagships)} flagship contact sheets created", flush=True)


if __name__ == "__main__":
    main()
