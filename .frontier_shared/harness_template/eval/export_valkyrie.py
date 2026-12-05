"""Export tasks to a Valkyrie-style directory layout.

STUB — the Valkyrie dataset format is not yet documented to us. This writes
a reasonable interim layout and must be revisited once Valkyrie dataset docs
are available:

  export/valkyrie/<task_id>/
      instruction.md    - the rendered condition prompt (default: A closed-book)
      grader.json       - {"gold": ..., "answer_type": ..., "tolerance": ...}

  python -m eval.export_valkyrie [--tasks tasks/tasks.jsonl]
                                 [--condition A|B|C]
                                 [--outdir export/valkyrie]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import prompts
from .run import load_jsonl, passage_for

REPO_ROOT = Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.export_valkyrie")
    ap.add_argument("--tasks", help="tasks.jsonl path")
    ap.add_argument("--condition", default="A", choices=list(prompts.CONDITIONS))
    ap.add_argument("--outdir", help="export dir (default export/valkyrie)")
    args = ap.parse_args(argv)

    tasks_path = Path(args.tasks) if args.tasks else REPO_ROOT / "tasks" / "tasks.jsonl"
    out_dir = Path(args.outdir) if args.outdir else REPO_ROOT / "export" / "valkyrie"
    tasks = load_jsonl(tasks_path)
    pool = load_jsonl(tasks_path.parent / "control_pool.jsonl")

    for t in tasks:
        d = out_dir / str(t["id"])
        d.mkdir(parents=True, exist_ok=True)
        passage = passage_for(t, args.condition, pool)
        user = prompts.build_user_prompt(t, passage)
        (d / "instruction.md").write_text(
            f"SYSTEM: {prompts.SYSTEM_PROMPT}\n\n{user}\n")
        (d / "grader.json").write_text(json.dumps({
            "task_id": t["id"],
            "answer_type": t.get("answer_type"),
            "gold": t.get("gold"),
            "tolerance": t.get("tolerance"),
            "choices": t.get("choices"),
        }, indent=2))
    print(f"STUB export (pending Valkyrie dataset docs): "
          f"{len(tasks)} tasks -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
