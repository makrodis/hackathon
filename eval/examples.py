"""Write results/<suite>/failure_examples.md per suite.

  python -m eval.examples [--suite NAME ...] [--dry-run]

Two sections:
  1. Knowledge-gap wins — (task, model) where A was wrong in a strict
     majority of repeats AND B was correct in a strict majority.
  2. Possible task problems — tasks where B was wrong in a strict majority
     for >= 2 distinct models.
"""

from __future__ import annotations

import argparse
import statistics
from collections import defaultdict
from pathlib import Path

from .suites import discover_suites, load_jsonl, REPO_ROOT

RESULTS_DIR = REPO_ROOT / "results"


def _cell_means(records):
    """(task, model, condition) -> (mean_correct, [records])."""
    cells = defaultdict(list)
    for r in records:
        if r.get("status") != "ok":
            continue
        cells[(r["task_id"], r["model_alias"], r["condition"])].append(r)
    out = {}
    for k, recs in cells.items():
        out[k] = (statistics.mean(1.0 if r.get("correct") else 0.0
                                  for r in recs), recs)
    return out


def _tail(text, n):
    text = (text or "").replace("\n", " ⏎ ")
    return text[-n:] if len(text) > n else text


def write_examples(suite_dir: Path, raw_path: Path, out_path: Path,
                   dry_run: bool) -> tuple[int, int]:
    tasks = {t["id"]: t for t in load_jsonl(suite_dir / "tasks.jsonl")[0]}
    records = load_jsonl(raw_path)[0]
    cells = _cell_means(records)

    wins, problems = [], []
    models = sorted({r["model_alias"] for r in records})
    task_ids = sorted({r["task_id"] for r in records})
    for tid in task_ids:
        t = tasks.get(tid, {})
        b_wrong_models = []
        for m in models:
            a = cells.get((tid, m, "A"))
            b = cells.get((tid, m, "B"))
            if a and b and a[0] < 0.5 < b[0]:
                wins.append((t, tid, m, a, b))
            if b and b[0] < 0.5:
                b_wrong_models.append((m, b))
        if len(b_wrong_models) >= 2:
            problems.append((t, tid, b_wrong_models))

    L = [f"# Failure examples — suite `{suite_dir.name}`",
         "",
         "_A wrong in majority of repeats + B correct in majority "
         "(knowledge gap closed by passage)_",
         ""]
    for t, tid, m, a, b in wins:
        a_rec = a[1][0]
        L += [f"### {tid} — model `{m}`",
              f"- category: {t.get('category')}",
              f"- question: {(t.get('question') or '')[:300]}",
              f"- gold: `{t.get('gold')}`",
              f"- stale_answer: `{t.get('stale_answer')}`"
              if "stale_answer" in t else "- stale_answer: —",
              f"- A response (repeat 0, tail): {_tail(a_rec.get('response'), 400)}",
              f"- B parsed answer: `{b[1][0].get('parsed')}`",
              ""]
    if not wins:
        L.append("(none)\n")

    L += ["## Possible task problems (B wrong for >=2 models)", ""]
    for t, tid, wrongs in problems:
        L.append(f"### {tid}")
        L.append(f"- question: {(t.get('question') or '')[:300]}")
        L.append(f"- gold: `{t.get('gold')}`")
        for m, b in wrongs:
            rec = b[1][0]
            L.append(f"- model `{m}` B response (tail): "
                     f"{_tail(rec.get('response'), 400)}"
                     f" | parsed=`{rec.get('parsed')}`"
                     f" truncated={rec.get('truncated')}")
        L.append("")
    if not problems:
        L.append("(none)")

    if dry_run:
        L.insert(0, "**DRY RUN — MOCK DATA**\n")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(L))
    return len(wins), len(problems)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.examples")
    ap.add_argument("--suite", action="append", dest="suites")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    out_base = RESULTS_DIR / "dryrun" if args.dry_run else RESULTS_DIR
    suite_dirs, notes = discover_suites(include_example=args.dry_run,
                                      names=args.suites)
    for n in notes:
        print(f"note: {n}")
    for sd in suite_dirs:
        raw = out_base / sd.name / "raw.jsonl"
        if not raw.exists():
            print(f"[{sd.name}] no raw.jsonl, skipping")
            continue
        out = out_base / sd.name / "failure_examples.md"
        nw, np_ = write_examples(sd, raw, out, args.dry_run)
        print(f"[{sd.name}] {nw} knowledge-gap wins, {np_} suspect tasks -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
