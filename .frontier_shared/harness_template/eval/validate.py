"""Validate tasks.jsonl before a run.

  python -m eval.validate [--tasks tasks/tasks.jsonl] [--dry-run] [--strict]

Checks:
  - required schema fields and answer_type-specific rules
  - every task has source_url
  - verified==true required for scoring runs (warn-only under --dry-run)
  - LEAK CHECK: gold (or correct choice option text) appearing verbatim in
    reference_passage — normalized, min length 3
  - passage word counts; flag B vs C length ratio > 1.5x

Exit 0 = clean (warnings allowed), 1 = errors found.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .score import normalize
from .run import load_jsonl, pick_control, word_count

REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED = ["id", "category", "question", "answer_type", "gold",
            "reference_passage", "source_url", "verified"]
ANSWER_TYPES = {"choice", "number", "exact", "set"}


def validate(tasks_path: Path, dry_run: bool) -> int:
    tasks = load_jsonl(tasks_path)
    pool = load_jsonl(tasks_path.parent / "control_pool.jsonl")
    errors, warnings = [], []

    if not tasks:
        errors.append(f"{tasks_path}: no tasks found")

    seen_ids = set()
    for i, t in enumerate(tasks):
        where = t.get("id", f"line {i + 1}")
        for f in REQUIRED:
            if f not in t:
                errors.append(f"{where}: missing required field {f!r}")
        tid = t.get("id")
        if tid in seen_ids:
            errors.append(f"{where}: duplicate task id")
        seen_ids.add(tid)

        at = t.get("answer_type")
        if at not in ANSWER_TYPES:
            errors.append(f"{where}: bad answer_type {at!r}")
            continue

        if not t.get("source_url"):
            errors.append(f"{where}: source_url is empty")
        if t.get("verified") is not True:
            msg = f"{where}: verified is not true"
            (warnings if dry_run else errors).append(msg)

        ref = t.get("reference_passage") or ""
        ref_wc = word_count(ref)
        ctrl = pick_control(t, pool)
        ctrl_wc = word_count(ctrl["text"]) if ctrl else 0

        # ---- leak check
        if at == "choice":
            choices = t.get("choices") or []
            if len(choices) < 2:
                errors.append(f"{where}: choice task needs >=2 choices")
            gold = t.get("gold")
            gold_txts = gold if isinstance(gold, list) else [gold]
            ref_norm = normalize(ref)
            for g in gold_txts:
                gs = str(g).strip()
                if len(gs) == 1 and gs.upper() in {
                        chr(ord("A") + k) for k in range(len(choices))}:
                    idx = ord(gs.upper()) - ord("A")
                    if idx < len(choices):
                        opt = normalize(choices[idx])
                        if len(opt) >= 3 and opt in ref_norm:
                            errors.append(
                                f"{where}: LEAK - correct option text "
                                f"{choices[idx]!r} appears in reference_passage")
                else:
                    gn = normalize(gs)
                    if len(gn) >= 3 and gn in ref_norm:
                        errors.append(
                            f"{where}: LEAK - correct option text {gs!r} "
                            "appears in reference_passage")
        else:
            gold = t.get("gold")
            gold_txts = gold if isinstance(gold, list) else [gold]
            ref_norm = normalize(ref)
            for g in gold_txts:
                gn = normalize(g)
                if len(gn) >= 3 and gn in ref_norm:
                    errors.append(
                        f"{where}: LEAK - gold {str(g)!r} appears verbatim in "
                        "reference_passage")
        if at == "number":
            try:
                float(t.get("gold"))
            except (TypeError, ValueError):
                errors.append(f"{where}: number task gold is not numeric")

        # ---- length ratio
        if ref_wc and ctrl_wc:
            ratio = max(ref_wc, ctrl_wc) / min(ref_wc, ctrl_wc)
            if ratio > 1.5:
                warnings.append(
                    f"{where}: B/C length mismatch ({ref_wc} vs {ctrl_wc} "
                    f"words, ratio {ratio:.2f} > 1.5)")
        elif ref_wc and not ctrl_wc:
            warnings.append(f"{where}: no control passage available")

        print(f"  {where}: ref={ref_wc}w ctrl={ctrl_wc}w type={at} "
              f"cat={t.get('category')}")

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"validate: {len(tasks)} tasks, {len(errors)} errors, "
          f"{len(warnings)} warnings")
    return 1 if errors else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.validate")
    ap.add_argument("--tasks", help="tasks.jsonl path")
    ap.add_argument("--dry-run", action="store_true",
                    help="warn (not error) on unverified tasks")
    args = ap.parse_args(argv)
    tasks_path = Path(args.tasks) if args.tasks else REPO_ROOT / "tasks" / "tasks.jsonl"
    return validate(tasks_path, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
