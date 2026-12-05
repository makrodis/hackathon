"""Analyze raw.jsonl -> summary.json + summary.md + main_chart.png.

  python -m eval.analyze [--raw results/raw.jsonl] [--outdir results] [--dry-run]

Accuracy is mean correctness over "ok" records (repeats averaged per task
first). 95% bootstrap CI clustered by task (resample tasks with replacement,
fixed seed). Gaps B-A and C-A with bootstrap CIs. Per-category B-A table.
Baseline row: analytic random-guess accuracy. Repeat agreement reported.
Dry-run output is loudly labeled and lives under results/dryrun/.
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

DRYRUN_BANNER = "**DRY RUN — MOCK DATA — NOT REAL RESULTS**"


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def task_mean(records: list[dict]) -> dict[str, float]:
    """task_id -> mean correctness across repeats."""
    by_task = defaultdict(list)
    for r in records:
        by_task[r["task_id"]].append(1.0 if r.get("correct") else 0.0)
    return {t: statistics.mean(v) for t, v in by_task.items()}


def bootstrap_ci(values: dict[str, float], n_boot: int, seed: int) -> tuple[float, float]:
    """Cluster bootstrap: resample task ids with replacement."""
    items = list(values.items())
    if not items:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        sample = [rng.choice(items)[1] for _ in items]
        means.append(statistics.mean(sample))
    means.sort()
    lo = means[int(0.025 * n_boot)]
    hi = means[min(int(0.975 * n_boot), n_boot - 1)]
    return (lo, hi)


def bootstrap_gap_ci(a: dict[str, float], b: dict[str, float],
                     n_boot: int, seed: int) -> tuple[float, float]:
    """CI of mean(b) - mean(a) over shared tasks."""
    keys = sorted(set(a) & set(b))
    if not keys:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_boot):
        sample = [rng.choice(keys) for _ in keys]
        diffs.append(statistics.mean(b[k] for k in sample)
                     - statistics.mean(a[k] for k in sample))
    diffs.sort()
    return (diffs[int(0.025 * n_boot)],
            diffs[min(int(0.975 * n_boot), n_boot - 1)])


def repeat_agreement(records: list[dict]) -> float | None:
    """Fraction of tasks where all repeats agree on correctness."""
    by_task = defaultdict(set)
    for r in records:
        by_task[r["task_id"]].add(bool(r.get("correct")))
    if not by_task:
        return None
    agree = sum(1 for v in by_task.values() if len(v) == 1)
    return agree / len(by_task)


def baseline_accuracy(tasks: list[dict]) -> float:
    """Analytic random-guess baseline: 1/n_choices for choice tasks; for other
    types, the accuracy of always answering the single most common gold value
    (a fixed guess scores on exactly the tasks sharing that gold)."""
    if not tasks:
        return 0.0
    gold_counts = defaultdict(int)
    n_nonchoice = 0
    for t in tasks:
        if t.get("answer_type") == "choice" and t.get("choices"):
            continue
        gold = t.get("gold")
        key = gold[0] if isinstance(gold, list) else gold
        gold_counts[str(key)] += 1
        n_nonchoice += 1
    best = max(gold_counts.values()) if gold_counts else 0
    total = 0.0
    for t in tasks:
        if t.get("answer_type") == "choice" and t.get("choices"):
            total += 1.0 / len(t["choices"])
        else:
            total += (best / n_nonchoice) if n_nonchoice else 0.0
    return total / len(tasks)


def analyze(raw_path: Path, tasks_path: Path, out_dir: Path,
            settings: dict, dry_run: bool) -> dict:
    records = load_jsonl(raw_path)
    tasks = load_jsonl(tasks_path)
    n_boot = settings.get("n_bootstrap", 2000)
    seed = settings.get("bootstrap_seed", 12345)

    ok = [r for r in records if r.get("status") == "ok"]
    errors = [r for r in records if r.get("status") == "error"]
    timeouts = [r for r in records if r.get("status") == "timeout"]

    cells = defaultdict(list)  # (model, condition) -> records
    for r in ok:
        cells[(r["model_alias"], r["condition"])].append(r)

    models = sorted({r["model_alias"] for r in records})
    summary = {"n_records": len(records), "n_ok": len(ok),
               "n_error": len(errors), "n_timeout": len(timeouts),
               "models": {}}

    per_task_by_cell = {}
    for m in models:
        row = {"conditions": {}}
        for cond in ("A", "B", "C"):
            recs = cells.get((m, cond), [])
            tm = task_mean(recs)
            per_task_by_cell[(m, cond)] = tm
            acc = statistics.mean(tm.values()) if tm else None
            lo, hi = bootstrap_ci(tm, n_boot, seed) if tm else (None, None)
            unp = sum(1 for r in recs if not r.get("parseable"))
            row["conditions"][cond] = {
                "accuracy": acc, "ci95": [lo, hi],
                "n_tasks": len(tm), "n_records": len(recs),
                "n_unparseable": unp,
            }
        row["repeat_agreement"] = repeat_agreement(
            [r for r in ok if r["model_alias"] == m])
        # gaps
        a = per_task_by_cell.get((m, "A"), {})
        for gap_name, cond in (("B_minus_A", "B"), ("C_minus_A", "C")):
            c = per_task_by_cell.get((m, cond), {})
            shared = set(a) & set(c)
            if shared:
                gap = (statistics.mean(c[k] for k in shared)
                       - statistics.mean(a[k] for k in shared))
                lo, hi = bootstrap_gap_ci(a, c, n_boot, seed)
            else:
                gap, lo, hi = None, None, None
            row[gap_name] = {"gap": gap, "ci95": [lo, hi]}
        summary["models"][m] = row

    # per-category B-A gaps
    by_cat = defaultdict(lambda: defaultdict(dict))
    cat_of = {t["id"]: t.get("category", "?") for t in tasks}
    for (m, cond), tm in per_task_by_cell.items():
        for tid, v in tm.items():
            by_cat[m][cat_of.get(tid, "?")].setdefault(cond, {})[tid] = v
    cat_table = {}
    for m, cats in by_cat.items():
        cat_table[m] = {}
        for cat, conds in cats.items():
            a_ids = set(conds.get("A", {}))
            b_ids = set(conds.get("B", {}))
            shared = a_ids & b_ids
            if shared:
                gap = (statistics.mean(conds["B"][k] for k in shared)
                       - statistics.mean(conds["A"][k] for k in shared))
                cat_table[m][cat] = {"B_minus_A": round(gap, 4),
                                     "n_tasks": len(shared)}
    summary["per_category_B_minus_A"] = cat_table
    summary["baseline_random"] = baseline_accuracy(tasks)
    summary["dry_run"] = dry_run

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    write_markdown(summary, tasks, out_dir / "summary.md", dry_run)
    write_chart(summary, out_dir / "main_chart.png", settings, dry_run)
    return summary


def _fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def write_markdown(summary: dict, tasks: list[dict], path: Path, dry_run: bool):
    L = []
    if dry_run:
        L.append(f"# EVAL RESULTS\n\n{DRYRUN_BANNER}\n")
    else:
        L.append("# EVAL RESULTS\n")
    L.append(f"Records: {summary['n_records']} "
             f"(ok {summary['n_ok']}, error {summary['n_error']}, "
             f"timeout {summary['n_timeout']})\n")

    L.append("## Accuracy by model × condition\n")
    L.append("| model | A (closed) | B (reference) | C (control) | B−A | C−A | unparseable | repeat agreement |")
    L.append("|---|---|---|---|---|---|---|---|")
    base = summary.get("baseline_random", 0)
    L.append(f"| *random baseline* | {_fmt(base)} | {_fmt(base)} | {_fmt(base)} | — | — | — | — |")
    for m, row in summary["models"].items():
        c = row["conditions"]
        unp = sum(c[k]["n_unparseable"] for k in ("A", "B", "C"))
        def cell(k):
            v = c.get(k, {})
            acc, ci = v.get("accuracy"), v.get("ci95") or [None, None]
            if acc is None:
                return "—"
            return f"{acc:.3f} [{ci[0]:.3f},{ci[1]:.3f}]"
        ba, ca = row["B_minus_A"], row["C_minus_A"]
        L.append(f"| {m} | {cell('A')} | {cell('B')} | {cell('C')} | "
                 f"{_fmt(ba['gap'])} | {_fmt(ca['gap'])} | {unp} | "
                 f"{_fmt(row['repeat_agreement'])} |")

    L.append("\n## Per-category B−A gap\n")
    cats = sorted({c for m in summary["per_category_B_minus_A"].values() for c in m})
    header = "| category | " + " | ".join(summary["models"].keys()) + " |"
    L.append(header)
    L.append("|" + "---|" * (len(summary["models"]) + 1))
    for cat in cats:
        cells_ = [str(summary["per_category_B_minus_A"].get(m, {}).get(cat, {}).get("B_minus_A", "—"))
                  for m in summary["models"]]
        L.append(f"| {cat} | " + " | ".join(cells_) + " |")

    L.append("")
    path.write_text("\n".join(L))


def write_chart(summary: dict, path: Path, settings: dict, dry_run: bool):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    models = list(summary["models"].keys())
    labels = ["baseline"] + models
    conds = ["A", "B", "C"]
    colors = {"A": "#888888", "B": "#2b7bbb", "C": "#d9a441"}
    base = summary.get("baseline_random", 0)

    x = list(range(len(labels)))
    width = 0.25
    fig, ax = plt.subplots(figsize=(max(6, 2.2 * len(labels)), 4.5))
    for i, cond in enumerate(conds):
        vals, yerr = [], []
        for lab in labels:
            if lab == "baseline":
                vals.append(base)
                yerr.append(0)
            else:
                c = summary["models"][lab]["conditions"].get(cond, {})
                acc = c.get("accuracy") or 0
                ci = c.get("ci95") or [acc, acc]
                vals.append(acc)
                yerr.append((acc - ci[0]) if ci[0] is not None else 0)
        ax.bar([xi + (i - 1) * width for xi in x], vals, width,
               label=cond, color=colors[cond], yerr=yerr, capsize=3,
               error_kw={"linewidth": 1})
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("accuracy")
    ax.set_ylim(0, 1.0)
    import textwrap
    title = "\n".join(textwrap.wrap(
        settings.get("chart_title", "Eval results"), 70))
    if dry_run:
        title = "DRY RUN — MOCK DATA\n" + title
    ax.set_title(title, fontsize=10)
    ax.legend(title="condition")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.analyze")
    ap.add_argument("--raw", help="raw.jsonl path")
    ap.add_argument("--tasks", help="tasks.jsonl path")
    ap.add_argument("--outdir", help="output dir (default: results/ or results/dryrun/)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    from .client import load_settings
    settings = load_settings()

    if args.dry_run:
        raw = Path(args.raw) if args.raw else REPO_ROOT / "results" / "dryrun" / "raw.jsonl"
        outdir = Path(args.outdir) if args.outdir else REPO_ROOT / "results" / "dryrun"
    else:
        raw = Path(args.raw) if args.raw else REPO_ROOT / "results" / "raw.jsonl"
        outdir = Path(args.outdir) if args.outdir else REPO_ROOT / "results"
    tasks_path = Path(args.tasks) if args.tasks else REPO_ROOT / "tasks" / "tasks.jsonl"

    s = analyze(raw, tasks_path, outdir, settings, args.dry_run)
    print(f"summary -> {outdir / 'summary.json'}, {outdir / 'summary.md'}, "
          f"{outdir / 'main_chart.png'}")
    print(f"models: {list(s['models'])}, records: {s['n_records']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
