"""Re-score raw.jsonl in place with the current scorer + tasks.jsonl.

  python -m eval.rescore [--suite NAME ...] [--dry-run]

Recomputes parsed / parseable / correct / wrong_kind / truncated for every
"ok" record from the stored `response` text (think-tags stripped, exactly as
the run-time scorer sees it). Atomic rewrite via tmp file + os.replace.
Prints per suite: records, unparseable before->after, correctness flips.
Idempotent — safe to run repeatedly and after scorer fixes.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from . import client as client_mod
from . import score, suites

RESULTS_DIR = suites.REPO_ROOT / "results"


def rescore_file(raw_path: Path, tasks: dict) -> dict:
    records = suites.load_jsonl(raw_path)[0]
    stats = {"n": 0, "unp_before": 0, "unp_after": 0, "flips": 0,
             "missing_task": 0}
    for r in records:
        if r.get("status") != "ok":
            continue
        stats["n"] += 1
        stats["unp_before"] += 0 if r.get("parseable") else 1
        t = tasks.get(r["task_id"])
        if t is None:
            stats["missing_task"] += 1
            continue
        s = score.score_response(client_mod.strip_think(r.get("response")), t)
        new_correct = bool(s["correct"])
        if new_correct != bool(r.get("correct")):
            stats["flips"] += 1
        r["parsed"] = s["parsed"]
        r["parseable"] = s["parseable"]
        r["correct"] = new_correct
        r["wrong_kind"] = s.get("wrong_kind")
        r["truncated"] = r.get("finish_reason") == "length"
        stats["unp_after"] += 0 if s["parseable"] else 1
    return stats, records


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.rescore")
    ap.add_argument("--suite", action="append", dest="suites")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    out_base = RESULTS_DIR / "dryrun" if args.dry_run else RESULTS_DIR
    suite_dirs, notes = suites.discover_suites(
        include_example=args.dry_run, names=args.suites)
    for n in notes:
        print(f"note: {n}")
    rc = 0
    for sd in suite_dirs:
        raw = out_base / sd.name / "raw.jsonl"
        if not raw.exists():
            print(f"[{sd.name}] no raw.jsonl, skipping")
            continue
        tasks = {t["id"]: t
                 for t in suites.load_jsonl(sd / "tasks.jsonl")[0]}
        stats, records = rescore_file(raw, tasks)
        fd, tmp = tempfile.mkstemp(dir=raw.parent, suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, raw)
        print(f"[{sd.name}] {stats['n']} ok records rescored: "
              f"unparseable {stats['unp_before']} -> {stats['unp_after']}, "
              f"correctness flips {stats['flips']}"
              + (f", MISSING TASK for {stats['missing_task']}"
                 if stats["missing_task"] else ""))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
