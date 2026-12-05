"""Export eval results for the demo frontend's static adapter.

The Lovable frontend's `static` adapter reads files from `public/data/` whose
field names mirror the harness outputs. This packages them:

  <out>/summary.json, headline.json   byte-for-byte copies of results/
  <out>/tasks/<suite>.jsonl           tasks.jsonl with a missing control_passage
                                      filled from the control pool (the text
                                      the harness actually used for condition C)
  <out>/raw/<suite>.jsonl             byte-for-byte copies of results/<suite>/
  <out>/meta.json                     model aliases/ids, generation settings,
                                      export timestamp

Suites exported = keys of results/summary.json, minus `example` and entries
marked dry_run. Usage:

  python -m eval.export_frontend [--results results] [--suites-dir suites]
                                 [--out frontend_data] [--zip]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from . import suites as suites_mod

REPO_ROOT = Path(__file__).resolve().parent.parent

# Bump when any exported field is added, removed or renamed, and update the
# Lovable frontend types (src/lib/eval/types.ts) to match.
SCHEMA_VERSION = 1

SETTINGS_KEYS = ("temperature", "top_p", "max_tokens", "repeats",
                 "reasoning_effort")


def _copy(src: Path, dst: Path, written: list[Path]) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    written.append(dst)


def _export_tasks(suite: str, suite_dir: Path, out_dir: Path,
                  written: list[Path]) -> None:
    tasks_path = suite_dir / "tasks.jsonl"
    if not tasks_path.exists():
        print(f"warning: {tasks_path} missing, "
              f"skipping tasks export for suite {suite!r}")
        return
    tasks, pool, errors = suites_mod.load_suite(suite_dir)
    for e in errors:
        print(f"warning: {e}")
    dst = out_dir / "tasks" / f"{suite}.jsonl"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", encoding="utf-8") as f:
        for t in tasks:
            if not t.get("control_passage"):
                ctrl = suites_mod.pick_control(t, pool)
                if ctrl:
                    t["control_passage"] = ctrl["text"]
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    written.append(dst)


def _model_ids(aliases: set[str], results_dir: Path,
               suite_names: list[str]) -> dict[str, str]:
    """model id of the first status==ok record per alias, fallback: alias."""
    model_ids: dict[str, str] = {}
    for s in suite_names:
        raw = results_dir / s / "raw.jsonl"
        if not raw.exists():
            continue
        for line in raw.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            a = rec.get("model_alias")
            if (a in aliases and a not in model_ids
                    and rec.get("status") == "ok"):
                model_ids[a] = rec.get("model") or a
        if len(model_ids) == len(aliases):
            break
    return model_ids


def _stamp(repo_dir: Path) -> tuple[str, str | None]:
    """(generated_at, source_commit) from the last commit touching the inputs,
    so re-exports are byte-identical until results/suites/config change.
    Falls back to the current UTC time if git is unavailable."""
    try:
        r = subprocess.run(
            ["git", "log", "-1", "--format=%cI%n%h", "--",
             "results", "suites", "config"],
            cwd=repo_dir, capture_output=True, text=True, timeout=10)
        lines = r.stdout.splitlines()
        if r.returncode == 0 and len(lines) >= 2 and lines[0].strip():
            return lines[0].strip(), lines[1].strip() or None
    except (OSError, subprocess.SubprocessError):
        pass
    return (datetime.now(timezone.utc).isoformat(timespec="seconds"), None)


def _build_meta(summary: dict, suite_names: list[str], results_dir: Path,
                config_dir: Path, generated_at: str,
                source_commit: str | None) -> dict:
    aliases = {a for s in suite_names for a in
               (summary.get(s) or {}).get("models", {})}
    cfg_path = config_dir / "models.json"
    cfg_order = ([m["alias"] for m in json.loads(cfg_path.read_text())]
                 if cfg_path.exists() else [])
    ordered = [a for a in cfg_order if a in aliases]
    ordered += sorted(a for a in aliases if a not in cfg_order)
    model_ids = _model_ids(set(ordered), results_dir, suite_names)

    settings: dict = {}
    settings_path = config_dir / "settings.json"
    if settings_path.exists():
        cfg = json.loads(settings_path.read_text())
        settings = {k: cfg[k] for k in SETTINGS_KEYS if k in cfg}

    return {
        "models": [{"alias": a, "model": model_ids.get(a, a)}
                   for a in ordered],
        "settings": settings,
        "generated_at": generated_at,
        "source_commit": source_commit,
        "schema_version": SCHEMA_VERSION,
    }


def export(results_dir, suites_dir, config_dir, out_dir,
           make_zip: bool = False, generated_at: str | None = None,
           source_commit: str | None = None) -> list[Path]:
    results_dir = Path(results_dir)
    suites_dir = Path(suites_dir)
    config_dir = Path(config_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    summary = json.loads((results_dir / "summary.json").read_text())

    written: list[Path] = []
    for name in ("summary.json", "headline.json"):
        src = results_dir / name
        if src.exists():
            _copy(src, out_dir / name, written)
        else:
            print(f"warning: {src} missing")

    skipped_dry = [s for s in summary
                   if (summary.get(s) or {}).get("dry_run")]
    for s in skipped_dry:
        print(f"suite {s!r}: dry_run, skipped")
    suite_names = [s for s in summary
                   if s != suites_mod.EXAMPLE_SUITE and s not in skipped_dry]

    for s in suite_names:
        _export_tasks(s, suites_dir / s, out_dir, written)
        raw_src = results_dir / s / "raw.jsonl"
        if raw_src.exists():
            _copy(raw_src, out_dir / "raw" / f"{s}.jsonl", written)
        else:
            print(f"warning: {raw_src} missing")

    if generated_at is None or source_commit is None:
        git_at, git_sha = _stamp(Path(results_dir).parent)
        if generated_at is None:
            generated_at = git_at
        if source_commit is None:
            source_commit = git_sha

    meta_path = out_dir / "meta.json"
    meta_path.write_text(json.dumps(
        _build_meta(summary, suite_names, results_dir, config_dir,
                    generated_at, source_commit),
        ensure_ascii=False, indent=2) + "\n")
    written.append(meta_path)

    for p in written:
        print(f"{p}: {p.stat().st_size} bytes")

    if make_zip:
        zip_path = out_dir.parent / f"{out_dir.name}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(out_dir.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(out_dir))
        print(f"{zip_path}: {zip_path.stat().st_size} bytes")
        written.append(zip_path)

    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.export_frontend")
    ap.add_argument("--results", default=str(REPO_ROOT / "results"),
                    help="results dir (default: %(default)s)")
    ap.add_argument("--suites-dir", default=str(REPO_ROOT / "suites"),
                    help="suites dir (default: %(default)s)")
    ap.add_argument("--out", default=str(REPO_ROOT / "frontend_data"),
                    help="output dir (default: %(default)s)")
    ap.add_argument("--zip", action="store_true", dest="make_zip",
                    help="also write <out>.zip (contents at zip root)")
    args = ap.parse_args(argv)
    export(args.results, args.suites_dir, REPO_ROOT / "config",
           args.out, make_zip=args.make_zip)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
