#!/usr/bin/env python3
"""Render demo/narration.json -> 1920x1080 slides + narration -> demo/demo.mp4.

  python demo/make_video.py [--say] [--narration demo/narration.json]
                            [--out demo/demo.mp4]

narration.json = [{"id","text","heading"?,"visual"}]; visual is one of:
  {"type":"title","title","subtitle"}
  {"type":"image","path"}
  {"type":"screenshot","path","caption"}
  {"type":"clip","path","caption"}   recorded browser mp4 over the slide
                                     (record with demo/record_clips.py)
  {"type":"text","lines":[...]}     prose; mono for "$"-lines / column-aligned
  {"type":"table","md_path","max_rows"}
  {"type":"bars","md_path","max_rows"}  2-col md table -> horizontal bars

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
import re
import subprocess
import sys
import textwrap
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = REPO_ROOT / "demo"
BUILD_DIR = DEMO_DIR / "build"
MAX_SECONDS = 120

ACCENT = "#2b7bbb"
INK = "#1a1a1a"
GRAY = "#8a8a8a"
CHIP = {"A": "#8a8a8a", "B": "#2b7bbb", "C": "#d9a441"}

sys.path.insert(0, str(REPO_ROOT))


# ------------------------------------------------------------------- slides

def _blank_fig():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    return fig, ax, plt


def draw_header(ax, heading: str | None):
    if not heading:
        return
    ax.text(0.05, 0.955, "Knowledge-Gap Evals", ha="left", va="center",
            fontsize=20, fontweight="bold", color=INK)
    ax.text(0.95, 0.955, heading, ha="right", va="center",
            fontsize=20, color=ACCENT)
    ax.plot([0.05, 0.95], [0.93, 0.93], color=ACCENT, linewidth=2.5)


def draw_slide_number(ax, i: int, n: int):
    ax.text(0.97, 0.018, f"{i} / {n}", ha="right", va="bottom",
            fontsize=12, color=GRAY)


def _is_mono(line: str) -> bool:
    return line.lstrip().startswith("$") or "  " in line


def _fit_fontsize(fig, ax, lines, box_w=0.74, box_h=0.72,
                  fmin=26, fmax=44):
    """Largest font (fmin..fmax) whose rendered block fits the box
    (fractions of slide width/height)."""
    renderer = fig.canvas.get_renderer()
    t = ax.text(0, 0, "", fontsize=fmax)
    probe_lines = [ln for ln in lines if ln.strip()] or [""]
    for fs in range(fmax, fmin - 1, -1):
        t.set_fontsize(fs)
        maxw = 0.0
        for ln in probe_lines:
            t.set_text(ln)
            t.set_fontfamily("monospace" if _is_mono(ln) else "DejaVu Sans")
            bb = t.get_window_extent(renderer=renderer)
            maxw = max(maxw, bb.width / 1920)
        need_h = len(lines) * fs * 1.35 / 72 / 10.8
        if maxw <= box_w and need_h <= box_h:
            t.remove()
            return fs
    t.remove()
    return fmin


def render_text(ax, fig, plt, lines_in):
    lines = []
    for ln in lines_in:
        if len(str(ln)) > 120:
            lines += textwrap.wrap(str(ln), 118) or [""]
        else:
            lines.append(str(ln))
    fs = _fit_fontsize(fig, ax, lines)
    step = fs * 1.35 / 72 / 10.8           # fraction per line at 1.35 spacing
    block_h = step * len(lines)
    y = 0.06 + (0.88 - block_h) / 2 + block_h   # top of vertically centered block
    x = 0.07
    for ln in lines:
        y -= step * 0.72  # baseline within the line's row
        m = re.match(r"^([ABC])\s+(.*)", ln)
        if m:
            letter, rest = m.group(1), m.group(2)
            chip_w = fs / 72 / 19.2 * 1.6
            chip_h = step * 0.78
            ax.add_patch(plt.Rectangle(
                (x, y - chip_h * 0.18), chip_w, chip_h,
                facecolor=CHIP[letter], edgecolor="none"))
            ax.text(x + chip_w / 2, y + chip_h * 0.28, letter,
                    ha="center", va="center", fontsize=fs * 0.62,
                    fontweight="bold", color="white")
            ax.text(x + chip_w + fs / 72 / 19.2 * 0.5, y, rest,
                    ha="left", va="center", fontsize=fs,
                    family="monospace", color=INK)
        else:
            ax.text(x, y, ln, ha="left", va="center", fontsize=fs,
                    family="monospace" if _is_mono(ln) else "DejaVu Sans",
                    color=INK)


def render_title(ax, visual):
    ax.text(0.5, 0.62, visual.get("title", ""), ha="center", va="center",
            fontsize=96, fontweight="bold", color=INK)
    ax.plot([0.28, 0.72], [0.50, 0.50], color=ACCENT, linewidth=5)
    for i, ln in enumerate(textwrap.wrap(visual.get("subtitle", ""), 62)):
        ax.text(0.5, 0.42 - i * 0.062, ln, ha="center", va="center",
                fontsize=40, color=ACCENT)
    ax.text(0.5, 0.05, "Frontier AI Evals Hackathon · Cornell · Dec 5 2026",
            ha="center", va="center", fontsize=20, color=GRAY)


def _fit_image_box(img_w, img_h, x0, y0, x1, y1):
    """Return (x, y, w, h) fitting the image in the box, preserving aspect."""
    box_w, box_h = x1 - x0, y1 - y0
    scale = min(box_w / (img_w / 1920), box_h / (img_h / 1080))
    w, h = img_w / 1920 * scale, img_h / 1080 * scale
    return x0 + (box_w - w) / 2, y0 + (box_h - h) / 2, w, h


def _video_size(path: Path) -> tuple[int, int]:
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0",
         str(path)],
        capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split(",")
    return int(w), int(h)


def clip_box(clip_path: Path):
    """(x, y, w, h) slide fractions for the clip, same box as screenshots."""
    w, h = _video_size(clip_path)
    return _fit_image_box(w, h, 0.10, 0.12, 0.90, 0.82)


def render_image(ax, visual, plt):
    img = plt.imread(str(REPO_ROOT / visual["path"]))
    h, w = img.shape[:2]
    x, y, iw, ih = _fit_image_box(w, h, 0.06, 0.05, 0.94, 0.90)
    ax.imshow(img, extent=(x, x + iw, y, y + ih), aspect="auto")


def render_screenshot(ax, visual, plt):
    img = plt.imread(str(REPO_ROOT / visual["path"]))
    h, w = img.shape[:2]
    x, y, iw, ih = _fit_image_box(w, h, 0.10, 0.12, 0.90, 0.82)
    # subtle drop shadow + border
    ax.add_patch(plt.Rectangle((x + 0.008, y - 0.010), iw, ih,
                               facecolor="#000000", alpha=0.15,
                               edgecolor="none", zorder=1))
    ax.imshow(img, extent=(x, x + iw, y, y + ih), aspect="auto", zorder=2)
    ax.add_patch(plt.Rectangle((x, y), iw, ih, facecolor="none",
                               edgecolor="#c8ccd2", linewidth=1.5, zorder=3))
    if visual.get("caption"):
        ax.text(0.5, y - 0.05, visual["caption"], ha="center", va="top",
                fontsize=22, color=GRAY, zorder=4)


def render_clip(ax, visual, plt):
    x, y, iw, ih = clip_box(REPO_ROOT / visual["path"])
    # same drop shadow + border + caption as render_screenshot; the slide
    # stays blank inside — the mp4 is overlaid there during encoding
    ax.add_patch(plt.Rectangle((x + 0.008, y - 0.010), iw, ih,
                               facecolor="#000000", alpha=0.15,
                               edgecolor="none", zorder=1))
    ax.add_patch(plt.Rectangle((x, y), iw, ih, facecolor="none",
                               edgecolor="#c8ccd2", linewidth=1.5, zorder=3))
    if visual.get("caption"):
        ax.text(0.5, y - 0.05, visual["caption"], ha="center", va="top",
                fontsize=22, color=GRAY, zorder=4)


def parse_md_table(path: Path, max_rows: int) -> list[list[str]]:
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


def render_table(ax, visual, plt):
    rows = parse_md_table(REPO_ROOT / visual["md_path"],
                          visual.get("max_rows", 10))
    if not rows:
        ax.text(0.5, 0.5, "(empty table)", ha="center", fontsize=30)
        return
    ncol = max(len(r) for r in rows)
    row_h = min(0.10, 0.78 / len(rows))
    y = 0.88
    for ri, row in enumerate(rows):
        if ri == 0:
            ax.add_patch(plt.Rectangle(
                (0.05, y - row_h), 0.90, row_h, facecolor=ACCENT,
                alpha=0.12, edgecolor="none"))
        for ci in range(ncol):
            cell = row[ci] if ci < len(row) else ""
            ax.text(0.06 + ci * (0.88 / ncol), y - row_h * 0.62,
                    cell[:60], ha="left", va="center",
                    fontsize=min(30, int(0.62 * row_h * 1080 / 72 * 1.6)),
                    family="DejaVu Sans", color=INK,
                    fontweight="bold" if ri == 0 else "normal")
        y -= row_h


def render_bars(ax, visual, plt):
    rows = parse_md_table(REPO_ROOT / visual["md_path"],
                          visual.get("max_rows", 12))
    if len(rows) < 2:
        ax.text(0.5, 0.5, "(no data)", ha="center", fontsize=30)
        return
    rows = rows[1:]  # drop header
    items = []
    for r in rows:
        label = r[0]
        try:
            val = float(re.sub(r"[^\d.\-]", "", r[1] if len(r) > 1 else ""))
        except ValueError:
            continue
        items.append((label, val))
    if not items:
        ax.text(0.5, 0.5, "(no data)", ha="center", fontsize=30)
        return
    vmax = max(v for _, v in items) or 1.0
    n = len(items)
    bar_h = 0.72 / n * 0.6
    y = 0.86
    label_x, bar_x, bar_maxw = 0.05, 0.42, 0.50
    for label, val in items:
        color = GRAY if "control" in label.lower() else ACCENT
        w = bar_maxw * val / vmax
        ax.add_patch(plt.Rectangle((bar_x, y - bar_h), w, bar_h,
                                   facecolor=color, edgecolor="none"))
        ax.text(label_x, y - bar_h / 2, label[:42], ha="left", va="center",
                fontsize=22, color=INK)
        ax.text(bar_x + w + 0.008, y - bar_h / 2, f"+{val:g}",
                ha="left", va="center", fontsize=22, color=INK,
                fontweight="bold")
        y -= 0.72 / n


def render_slide(visual: dict, out_png: Path, heading: str | None,
                 slide_i: int, slide_n: int):
    fig, ax, plt = _blank_fig()
    vt = visual.get("type")
    draw_header(ax, heading)
    if vt != "title":
        draw_slide_number(ax, slide_i, slide_n)
    if vt == "title":
        render_title(ax, visual)
    elif vt == "image":
        render_image(ax, visual, plt)
    elif vt == "screenshot":
        render_screenshot(ax, visual, plt)
    elif vt == "clip":
        render_clip(ax, visual, plt)
    elif vt == "text":
        render_text(ax, fig, plt, visual.get("lines", []))
    elif vt == "table":
        render_table(ax, visual, plt)
    elif vt == "bars":
        render_bars(ax, visual, plt)
    else:
        ax.text(0.5, 0.5, f"(unknown visual {vt!r})", ha="center", fontsize=30)
    fig.savefig(out_png, dpi=100)
    plt.close(fig)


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
    for seg in segments:
        v = seg["visual"]
        if v.get("type") == "clip" and not (REPO_ROOT / v["path"]).exists():
            print(f"ERROR: missing clip {v['path']} — record it first with "
                  f"`python demo/record_clips.py`", file=sys.stderr)
            return 2
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    # identical encode params for every segment so concat -c copy is clean
    enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"]
    seg_mp4s, total = [], 0.0
    for i, seg in enumerate(segments):
        png = BUILD_DIR / f"seg_{i:02d}.png"
        audio = BUILD_DIR / f"seg_{i:02d}.audio"
        render_slide(seg["visual"], png, seg.get("heading"),
                     i + 1, len(segments))
        if not args.say and tts_elevenlabs(seg["text"], audio):
            pass
        else:
            tts_say(seg["text"], audio)
        dur = audio_duration(audio) + 0.4
        total += dur
        mp4 = BUILD_DIR / f"seg_{i:02d}.mp4"
        if seg["visual"].get("type") == "clip":
            clip = REPO_ROOT / seg["visual"]["path"]
            cx, cy, cw, ch = clip_box(clip)
            ox, oy = round(cx * 1920), round((1 - (cy + ch)) * 1080)
            ow, oh = round(cw * 1920), round(ch * 1080)
            fc = (f"[1:v]fps=30,scale={ow}:{oh},tpad=stop_mode=clone:"
                  f"stop_duration={dur},trim=duration={dur},"
                  f"setpts=PTS-STARTPTS[c];[0:v]fps=30[bg];"
                  f"[bg][c]overlay={ox}:{oy},format=yuv420p[v]")
            subprocess.run(
                ["ffmpeg", "-y", "-loop", "1", "-i", str(png),
                 "-i", str(clip), "-i", str(audio),
                 "-filter_complex", fc, "-map", "[v]", "-map", "2:a",
                 "-af", f"apad=whole_dur={dur}", "-t", f"{dur}"] + enc +
                ["-movflags", "+faststart", str(mp4)],
                check=True, capture_output=True)
        else:
            subprocess.run(
                ["ffmpeg", "-y", "-loop", "1", "-i", str(png),
                 "-i", str(audio),
                 "-af", f"apad=whole_dur={dur}", "-t", f"{dur}"] + enc +
                ["-movflags", "+faststart", str(mp4)],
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
