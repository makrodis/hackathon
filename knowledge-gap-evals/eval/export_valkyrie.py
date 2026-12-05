"""Export tasks to a Valkyrie-style directory layout.

STUB — the Valkyrie dataset format is not yet documented to us. This writes
a reasonable interim layout and must be revisited once Valkyrie dataset docs
are available:

  export/valkyrie/<suite>/<task_id>/
      instruction.md    - the rendered condition prompt (default: A closed-book)
      grader.json       - {"gold": ..., "answer_type": ..., "tolerance": ...}

  python -m eval.export_valkyrie [--suite NAME ...]
                                 [--condition A|B|C]
                                 [--outdir export/valkyrie]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import prompts, suites

REPO_ROOT = Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.export_valkyrie")
    ap.add_argument("--suite", action="append", dest="suites")
    ap.add_argument("--condition", default="A", choices=list(prompts.CONDITIONS))
    ap.add_argument("--outdir", help="export dir (default export/valkyrie)")
    args = ap.parse_args(argv)

    out_dir = Path(args.outdir) if args.outdir else REPO_ROOT / "export" / "valkyrie"
    suite_dirs, notes = suites.discover_suites(include_example=True,
                                             names=args.suites)
    for n in notes:
        print(f"note: {n}")

    total = 0
    for sd in suite_dirs:
        tasks, pool, errors = suites.load_suite(sd)
        if errors:
            print(f"skipping suite {sd.name!r}: {errors[0]}")
            continue
        for t in tasks:
            d = out_dir / sd.name / str(t["id"])
            d.mkdir(parents=True, exist_ok=True)
            passage = suites.passage_for(t, args.condition, pool)
            user = prompts.build_user_prompt(t, passage)
            (d / "instruction.md").write_text(
                f"SYSTEM: {prompts.SYSTEM_PROMPT}\n\n{user}\n")
            (d / "grader.json").write_text(json.dumps({
                "suite": sd.name,
                "task_id": t["id"],
                "answer_type": t.get("answer_type"),
                "gold": t.get("gold"),
                "tolerance": t.get("tolerance"),
                "choices": t.get("choices"),
            }, indent=2))
            total += 1
    print(f"STUB export (pending Valkyrie dataset docs): "
          f"{total} tasks -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
