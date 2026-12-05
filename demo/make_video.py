#!/usr/bin/env python3
"""Render demo/narration.json -> 1920x1080 slides + narration -> demo/demo.mp4.

  python demo/make_video.py [--say] [--narration demo/narration.json]
                            [--out demo/demo.mp4]

narration.json = [{"id","text","visual"}] where visual is one of:
  {"type":"title","title","subtitle"}
  {"type":"image","path"}
  {"type":"text","lines":[...]}         monospace slide (terminal output etc.)
  {"type":"table","md_path","max_rows"} first markdown table in the file

Audio: ElevenLabs TTS when ELEVENLABS_API_KEY is set (model
eleven_multilingual_v2, calm default voice) unless --say is given;
otherwise macOS `say -v Samantha -r 185`.
Each segment duration = audio length + 0.4 s. Hard fail if total > 120 s.
Slides/intermediates go to demo/build/.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = REPO_ROOT / "demo"
BUILD_DIR = DEMO_DIR / "build"
ACCENT = "#2b7bbb"
MAX_SECONDS = 120

sys.path.insert(0, str(REPO_ROOT))


# ------------------------------------------------------------------- slides

def render_slide(visual: dict, out_png: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    vt = visual.get("type")
    if vt == "title":
        ax.text(0.5, 0.58, visual.get("title", ""), ha="center", va="center",
                fontsize=54, fontweight="bold", color="#1a1a1a",
                wrap=True)
        ax.text(0.5, 0.40, visual.get("subtitle", ""), ha="center",
                va="center", fontsize=26, color=ACCENT, wrap=True)
        ax.plot([0.3, 0.7], [0.30, 0.30], color=ACCENT, linewidth=4)
    elif vt == "image":
        img = plt.imread(str(REPO_ROOT / visual["path"]))
        ax.imshow(img)
        ax.set_aspect("auto")
    elif vt == "text":
        lines = []
        for ln in visual.get("lines", []):
            lines += textwrap.wrap(str(ln), 110) or [""]
        max_lines = 30
        lines = lines[:max_lines]
        ax.add_patch(plt.Rectangle((0.05, 0.06), 0.90, 0.88,
                                   facecolor="#f4f5f7", edgecolor="#d0d3d9",
                                   linewidth=1))
        y = 0.90
        step = min(0.82 / max(len(lines), 1), 0.055)
        for ln in lines:
            color = ACCENT if ln.startswith(("===", "##", "| model")) \
                else "#1a1a1a"
            ax.text(0.08, y, ln, ha="left", va="top", fontsize=15,
                    family="monospace", color=color)
            y -= step
    elif vt == "table":
        rows = parse_md_table(REPO_ROOT / visual["md_path"],
                              visual.get("max_rows", 10))
        if not rows:
            ax.text(0.5, 0.5, "(empty table)", ha="center", fontsize=24)
        else:
            ncol = max(len(r) for r in rows)
            n = len(rows)
            row_h = 0.80 / max(n, 1)
            for ri, row in enumerate(rows):
                y = 0.90 - ri * row_h
                if ri == 0:
                    ax.add_patch(plt.Rectangle((0.04, y - row_h + 0.01), 0.92,
                                               row_h, facecolor=ACCENT,
                                               alpha=0.12, edgecolor="none"))
                for ci in range(ncol):
                    cell = row[ci] if ci < len(row) else ""
                    ax.text(0.05 + ci * (0.90 / ncol), y,
                            cell[:48], ha="left", va="top", fontsize=14,
                            family="monospace", color="#1a1a1a",
                            fontweight="bold" if ri == 0 else "normal")
    else:
        ax.text(0.5, 0.5, f"(unknown visual {vt!r})", ha="center", fontsize=24)
    fig.savefig(out_png, dpi=100)
    plt.close(fig)


def parse_md_table(path: Path, max_rows: int) -> list[list[str]]:
    """Extract the first markdown table; skip the --- separator row."""
    rows = []
    if not path.exists():
        return rows
    in_table = False
    for line in path.read_text().splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            rows.append(cells)
            in_table = True
            if len(rows) >= max_rows:
                break
        elif in_table:
            break
    return rows


# -------------------------------------------------------------------- audio

def tts_elevenlabs(text: str, out_path: Path) -> bool:
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        return False
    import requests
    voice = "21m00Tcm4TlvDq8ikWAM"  # Rachel — calm default
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        json={"text": text, "model_id": "eleven_multilingual_v2",
              "voice_settings": {"stability": 0.6, "similarity_boost": 0.75}},
        timeout=120)
    if r.status_code != 200:
        print(f"  elevenlabs HTTP {r.status_code}, falling back to `say`")
        return False
    out_path.write_bytes(r.content)
    return True


def tts_say(text: str, out_path: Path):
    try:
        subprocess.run(["say", "-v", "Samantha", "-r", "185",
                        "-o", str(out_path), text],
                       check=True, capture_output=True)
    except subprocess.CalledProcessError:
        subprocess.run(["say", "-o", str(out_path), text], check=True)


def audio_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


# --------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--say", action="store_true",
                    help="force macOS `say` even if ELEVENLABS_API_KEY is set")
    ap.add_argument("--narration", default=str(DEMO_DIR / "narration.json"))
    ap.add_argument("--out", default=str(DEMO_DIR / "demo.mp4"))
    args = ap.parse_args(argv)

    from eval.client import load_dotenv
    load_dotenv()

    segments = json.loads(Path(args.narration).read_text())
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    seg_mp4s, total = [], 0.0
    for i, seg in enumerate(segments):
        png = BUILD_DIR / f"seg_{i:02d}.png"
        audio = BUILD_DIR / f"seg_{i:02d}.audio"
        render_slide(seg["visual"], png)
        if not args.say and tts_elevenlabs(seg["text"], audio):
            pass
        else:
            tts_say(seg["text"], audio)
        dur = audio_duration(audio) + 0.4
        total += dur
        mp4 = BUILD_DIR / f"seg_{i:02d}.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-loop", "1", "-i", str(png), "-i", str(audio),
             "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "128k",
             "-af", f"apad=whole_dur={dur}", "-t", f"{dur}",
             "-movflags", "+faststart", str(mp4)],
            check=True, capture_output=True)
        seg_mp4s.append(mp4)
        print(f"  [{seg.get('id', i)}] {dur:.1f}s")

    if total > MAX_SECONDS:
        print(f"ERROR: total {total:.1f}s exceeds {MAX_SECONDS}s limit",
              file=sys.stderr)
        return 2
    lst = BUILD_DIR / "concat.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in seg_mp4s))
    out = Path(args.out)
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(out)],
                   check=True, capture_output=True)
    print(f"{out} written: {total:.1f}s total ({len(segments)} segments)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
