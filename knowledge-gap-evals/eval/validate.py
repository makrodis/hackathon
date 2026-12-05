"""Validate suite task files before a run.

  python -m eval.validate [--suite NAME ...] [--dry-run]

Per-suite checks (a suite with no tasks.jsonl is skipped with a note; a
suite with invalid JSON fails that suite only — others still validate):
  - required schema fields and answer_type-specific rules
  - every task has source_url; verified==true required for scoring runs
    (warn-only under --dry-run)
  - LEAK CHECK: gold / correct choice option text appearing verbatim in
    reference_passage (normalized, min length 3)
  - passage word counts; B vs C length ratio flagged at > 1.5x

Exit 0 = all loaded suites clean (warnings allowed), 1 = any errors.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .score import normalize
from .suites import (discover_suites, load_jsonl, load_suite, pick_control,
                     word_count, SUITES_DIR)

REQUIRED = ["id", "category", "question", "answer_type", "gold",
            "reference_passage", "source_url", "verified"]
ANSWER_TYPES = {"choice", "number", "exact", "set"}


def check_tasks(tasks: list[dict], pool: list[dict],
                dry_run: bool) -> tuple[list[str], list[str]]:
    """Schema + leak + length checks. Returns (errors, warnings)."""
    errors, warnings = [], []
    seen_ids = set()
    for i, t in enumerate(tasks):
        where = t.get("id", f"task #{i + 1}")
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
        ref_norm = normalize(ref)

        # ---- leak check
        if at == "choice":
            choices = t.get("choices") or []
            if len(choices) < 2:
                errors.append(f"{where}: choice task needs >=2 choices")
            labels = {chr(ord("A") + k) for k in range(len(choices))}
            gold_txts = t.get("gold") if isinstance(t.get("gold"), list) \
                else [t.get("gold")]
            for g in gold_txts:
                gs = str(g).strip()
                if len(gs) == 1 and gs.upper() in labels:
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
            gold_txts = t.get("gold") if isinstance(t.get("gold"), list) \
                else [t.get("gold")]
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
    return errors, warnings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.validate")
    ap.add_argument("--suite", action="append", dest="suites")
    ap.add_argument("--dry-run", action="store_true",
                    help="warn (not error) on unverified tasks")
    args = ap.parse_args(argv)

    suite_dirs, notes = discover_suites(include_example=args.dry_run,
                                      names=args.suites)
    for n in notes:
        print(f"note: {n}")
    if not suite_dirs:
        print("validate: no suites found", file=sys.stderr)
        return 1

    any_errors = False
    for sd in suite_dirs:
        tasks, pool, load_errors = load_suite(sd)
        errors, warnings = check_tasks(tasks, pool, args.dry_run)
        all_errors = load_errors + errors
        for t in tasks:
            ref_wc = word_count(t.get("reference_passage") or "")
            ctrl = pick_control(t, pool)
            ctrl_wc = word_count(ctrl["text"]) if ctrl else 0
            print(f"  [{sd.name}] {t.get('id')}: ref={ref_wc}w "
                  f"ctrl={ctrl_wc}w type={t.get('answer_type')} "
                  f"cat={t.get('category')}")
        for w in warnings:
            print(f"WARNING[{sd.name}]: {w}")
        for e in all_errors:
            print(f"ERROR[{sd.name}]: {e}", file=sys.stderr)
        print(f"validate[{sd.name}]: {len(tasks)} tasks, "
              f"{len(all_errors)} errors, {len(warnings)} warnings")
        if all_errors:
            any_errors = True
    return 1 if any_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
