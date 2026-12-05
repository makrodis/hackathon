#!/usr/bin/env python3
"""Record the browser clips used by narration.json's {"type":"clip"} visuals.

  python demo/record_clips.py [--only sources failures repo]

Needs playwright (demo/requirements-demo.txt) + Chromium
(`python -m playwright install chromium`). Each scene loads a public
GitHub page in headless Chromium (1344x756 — exactly the on-slide box, so
no scaling), plays its actions, and the trimmed recording lands in
demo/clips/<id>.mp4 (h264, yuv420p, 30 fps, silent). The page-load lead-in
is measured with a monotonic clock and cut with `ffmpeg -ss`.
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = REPO_ROOT / "demo"
CLIPS_DIR = DEMO_DIR / "clips"
RAW_DIR = DEMO_DIR / "build" / "clips_raw"

VIEW_W, VIEW_H = 1344, 756  # the exact on-slide box size

# duration = narration audio length (demo/build/seg_NN.audio) + 0.4 s,
# rounded up to 0.1 s: sources 7.78->8.2, failures 5.16->5.6, repo 6.04->6.5.
SCENES = [
    {
        "id": "sources",
        "url": "https://github.com/makrodis/hackathon/blob/main/"
               "knowledge-gap-evals/suites/open/SOURCES.md",
        "duration": 8.2,
        "actions": [
            {"wait": 1.0},
            # open-001 row to upper third, then hover its IRS link
            {"scroll_to": 'tr:has-text("open-001")', "position": 0.28,
             "ms": 2800},
            {"hover": 'tr:has-text("open-001") a[href*="irs.gov"]'},
        ],
    },
    {
        "id": "failures",
        "url": "https://github.com/makrodis/hackathon/blob/main/"
               "knowledge-gap-evals/results/systems/failure_examples.md",
        "duration": 5.6,
        "actions": [
            {"wait": 1.0},
            # drift slowly through the systems-006 example blocks
            {"scroll_to": 'h3:has-text("systems-007")', "position": 0.85,
             "ms": 4000},
        ],
    },
    {
        "id": "repo",
        "url": "https://github.com/makrodis/hackathon/tree/main/"
               "knowledge-gap-evals",
        "duration": 6.5,
        "actions": [
            {"wait": 1.0},
            # README headline paragraph near the top, chart below it
            {"scroll_to": 'article p:has-text("Four open-weight models")',
             "position": 0.12, "ms": 3200},
        ],
    },
]

SMOOTH_SCROLL_JS = """
([targetY, ms]) => new Promise(resolve => {
    const startY = window.scrollY;
    const t0 = performance.now();
    const ease = t => t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2;
    const step = now => {
        const t = Math.min(1, (now - t0) / ms);
        window.scrollTo(0, startY + (targetY - startY) * ease(t));
        if (t < 1) requestAnimationFrame(step);
        else resolve();
    };
    requestAnimationFrame(step);
})
"""

DISMISS_JS = """
() => {
    const sels = [
        '.js-cookie-consent-banner', '#cookie-consent-banner',
        '[data-testid="marketing-banner"]', '.js-signup-banner',
        '.SignupBanner', '.js-notice'
    ];
    for (const sel of sels)
        document.querySelectorAll(sel).forEach(e => e.remove());
    for (const b of document.querySelectorAll('button, [role="button"]'))
        if (/^(dismiss|accept all cookies|accept cookies)$/i
                .test((b.textContent || '').trim()))
            b.click();
}
"""


def smooth_scroll_to(page, selector: str, position: float, ms: int):
    loc = page.locator(selector).first
    loc.wait_for(state="visible", timeout=15000)
    target = loc.evaluate(
        """(el, pos) => {
            const r = el.getBoundingClientRect();
            const max = document.documentElement.scrollHeight
                        - window.innerHeight;
            return Math.max(0, Math.min(max,
                window.scrollY + r.top - pos * window.innerHeight));
        }""", position)
    page.evaluate(SMOOTH_SCROLL_JS, [target, ms])


def run_actions(page, actions):
    for act in actions:
        if "wait" in act:
            page.wait_for_timeout(act["wait"] * 1000)
        elif "scroll_to" in act:
            smooth_scroll_to(page, act["scroll_to"],
                             act.get("position", 0.3), act.get("ms", 2500))
        elif "scroll_by" in act:
            target = page.evaluate(
                "(px) => Math.max(0, Math.min("
                "document.documentElement.scrollHeight - window.innerHeight,"
                " window.scrollY + px))", act["scroll_by"])
            page.evaluate(SMOOTH_SCROLL_JS, [target, act.get("ms", 2500)])
        elif "hover" in act:
            try:
                page.locator(act["hover"]).first.hover(timeout=5000)
            except Exception as e:
                print(f"    hover {act['hover']!r} failed (ignored): {e}")
        else:
            raise ValueError(f"unknown action {act!r}")


def record_scene(pw, scene) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    browser = pw.chromium.launch(headless=True)
    ctx = browser.new_context(
        viewport={"width": VIEW_W, "height": VIEW_H},
        device_scale_factor=1,
        record_video_dir=str(RAW_DIR),
        record_video_size={"width": VIEW_W, "height": VIEW_H},
        color_scheme="light",
        locale="en-US")
    t0 = time.monotonic()          # video starts when the page is created
    page = ctx.new_page()
    page.goto(scene["url"], wait_until="load", timeout=60000)
    page.wait_for_timeout(600)     # let the markdown body render
    page.evaluate(DISMISS_JS)
    ready = time.monotonic()
    lead = ready - t0
    try:
        run_actions(page, scene["actions"])
    except Exception as e:
        print(f"    actions for {scene['id']} failed partway: {e}")
    remain = scene["duration"] - (time.monotonic() - ready)
    if remain > 0:
        page.wait_for_timeout(remain * 1000)
    ctx.close()
    browser.close()

    webm = Path(page.video.path())
    out = CLIPS_DIR / f"{scene['id']}.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{lead:.3f}", "-i", str(webm),
         "-t", f"{scene['duration']:.3f}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
         "-an", str(out)],
        check=True, capture_output=True)
    print(f"  [{scene['id']}] lead={lead:.2f}s -> {out}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None,
                    help="record only these scene ids")
    args = ap.parse_args(argv)

    from playwright.sync_api import sync_playwright
    scenes = [s for s in SCENES
              if args.only is None or s["id"] in args.only]
    if not scenes:
        print(f"no scenes match --only {args.only}", file=sys.stderr)
        return 2
    with sync_playwright() as pw:
        for scene in scenes:
            print(f"recording {scene['id']} ({scene['duration']}s)...")
            record_scene(pw, scene)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
