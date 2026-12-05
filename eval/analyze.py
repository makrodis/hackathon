"""Analyze results: per-suite summary.json/summary.md/main_chart.png plus a
combined results/summary.md and results/main_chart.png across suites.

  python -m eval.analyze [--suite NAME ...] [--dry-run]

Accuracy = mean correctness over "ok" records (repeats averaged per task
first). 95% bootstrap CI clustered by task (fixed seed). Gaps B-A and C-A.
Per-category B-A table. Analytic random baseline. Repeat agreement.
Stale-rate table when any task carries stale_answer; truncated counts
(finish_reason == "length") reported alongside unparseable.
Dry-run output is loudly labeled and lives under results/dryrun/.
"""

from __future__ import annotations

import argparse
import random
import statistics
import textwrap
from collections import defaultdict
from pathlib import Path

from .client import load_settings
from .suites import discover_suites, load_jsonl, REPO_ROOT

RESULTS_DIR = REPO_ROOT / "results"
DRYRUN_BANNER = "**DRY RUN — MOCK DATA — NOT REAL RESULTS**"


def task_mean(records: list[dict]) -> dict[str, float]:
    by_task = defaultdict(list)
    for r in records:
        by_task[r["task_id"]].append(1.0 if r.get("correct") else 0.0)
    return {t: statistics.mean(v) for t, v in by_task.items()}


def bootstrap_ci(values: dict[str, float], n_boot: int, seed: int):
    items = list(values.items())
    if not items:
        return (None, None)
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        means.append(statistics.mean(rng.choice(items)[1] for _ in items))
    means.sort()
    return (means[int(0.025 * n_boot)],
            means[min(int(0.975 * n_boot), n_boot - 1)])


def bootstrap_gap_ci(a, b, n_boot, seed):
    keys = sorted(set(a) & set(b))
    if not keys:
        return (None, None)
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_boot):
        sample = [rng.choice(keys) for _ in keys]
        diffs.append(statistics.mean(b[k] for k in sample)
                     - statistics.mean(a[k] for k in sample))
    diffs.sort()
    return (diffs[int(0.025 * n_boot)],
            diffs[min(int(0.975 * n_boot), n_boot - 1)])


def repeat_agreement(records):
    by_task = defaultdict(set)
    for r in records:
        by_task[r["task_id"]].add(bool(r.get("correct")))
    if not by_task:
        return None
    return sum(1 for v in by_task.values() if len(v) == 1) / len(by_task)


def baseline_accuracy(tasks: list[dict]) -> float:
    """1/n_choices for choice tasks; for other types, the accuracy of always
    answering the single most common gold value."""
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


def analyze_suite(records: list[dict], tasks: list[dict],
                  settings: dict) -> dict:
    n_boot = settings.get("n_bootstrap", 2000)
    seed = settings.get("bootstrap_seed", 12345)
    ok = [r for r in records if r.get("status") == "ok"]
    has_stale = any("stale_answer" in t for t in tasks)

    cells = defaultdict(list)
    for r in ok:
        cells[(r["model_alias"], r["condition"])].append(r)

    models = sorted({r["model_alias"] for r in records})
    summary = {"n_records": len(records), "n_ok": len(ok),
               "n_error": sum(1 for r in records if r.get("status") == "error"),
               "n_timeout": sum(1 for r in records if r.get("status") == "timeout"),
               "has_stale": has_stale, "models": {}}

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
            trunc = sum(1 for r in recs if r.get("truncated"))
            wrongs = [r for r in recs
                      if r.get("parseable") and not r.get("correct")]
            n_stale = sum(1 for r in wrongs if r.get("wrong_kind") == "stale")
            row["conditions"][cond] = {
                "accuracy": acc, "ci95": [lo, hi],
                "n_tasks": len(tm), "n_records": len(recs),
                "n_unparseable": unp, "n_truncated": trunc,
                "n_stale": n_stale, "n_wrong_parseable": len(wrongs),
            }
        row["repeat_agreement"] = repeat_agreement(
            [r for r in ok if r["model_alias"] == m])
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

    cat_of = {t["id"]: t.get("category", "?") for t in tasks}
    by_cat = defaultdict(lambda: defaultdict(dict))
    for (m, cond), tm in per_task_by_cell.items():
        for tid, v in tm.items():
            by_cat[m][cat_of.get(tid, "?")].setdefault(cond, {})[tid] = v
    cat_table = {}
    for m, cats in by_cat.items():
        cat_table[m] = {}
        for cat, conds in cats.items():
            shared = set(conds.get("A", {})) & set(conds.get("B", {}))
            if shared:
                gap = (statistics.mean(conds["B"][k] for k in shared)
                       - statistics.mean(conds["A"][k] for k in shared))
                cat_table[m][cat] = {"B_minus_A": round(gap, 4),
                                     "n_tasks": len(shared)}
    summary["per_category_B_minus_A"] = cat_table
    summary["baseline_random"] = baseline_accuracy(tasks)
    return summary


def _fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def suite_markdown(suite: str, summary: dict) -> list[str]:
    L = [f"## Suite `{suite}`\n"]
    L.append(f"Records: {summary['n_records']} "
             f"(ok {summary['n_ok']}, error {summary['n_error']}, "
             f"timeout {summary['n_timeout']})\n")
    L.append("| model | A (closed) | B (reference) | C (control) | B−A | C−A | unparseable | truncated | repeat agreement |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    base = summary.get("baseline_random", 0)
    L.append(f"| *random baseline* | {_fmt(base)} | {_fmt(base)} | {_fmt(base)} | — | — | — | — | — |")
    for m, row in summary["models"].items():
        c = row["conditions"]
        unp = sum(c[k]["n_unparseable"] for k in ("A", "B", "C"))
        tru = sum(c[k]["n_truncated"] for k in ("A", "B", "C"))

        def cell(k):
            v = c.get(k, {})
            acc, ci = v.get("accuracy"), v.get("ci95") or [None, None]
            if acc is None:
                return "—"
            return f"{acc:.3f} [{ci[0]:.3f},{ci[1]:.3f}]"
        ba, ca = row["B_minus_A"], row["C_minus_A"]
        L.append(f"| {m} | {cell('A')} | {cell('B')} | {cell('C')} | "
                 f"{_fmt(ba['gap'])} | {_fmt(ca['gap'])} | {unp} | {tru} | "
                 f"{_fmt(row['repeat_agreement'])} |")

    cats = sorted({c for m in summary["per_category_B_minus_A"].values()
                   for c in m})
    if cats:
        L.append("\nPer-category B−A gap:\n")
        L.append("| category | " + " | ".join(summary["models"].keys()) + " |")
        L.append("|" + "---|" * (len(summary["models"]) + 1))
        for cat in cats:
            cells_ = [str(summary["per_category_B_minus_A"].get(m, {})
                          .get(cat, {}).get("B_minus_A", "—"))
                      for m in summary["models"]]
            L.append(f"| {cat} | " + " | ".join(cells_) + " |")

    if summary.get("has_stale"):
        L.append("\nStale-rate (stale answers / wrong parseable answers):\n")
        L.append("| model | A | B | C |")
        L.append("|---|---|---|---|")
        for m, row in summary["models"].items():
            cells_ = []
            for cond in ("A", "B", "C"):
                v = row["conditions"].get(cond, {})
                w = v.get("n_wrong_parseable", 0)
                s = v.get("n_stale", 0)
                cells_.append(f"{s}/{w} ({s / w:.2f})" if w else "0/0 (—)")
            L.append(f"| {m} | " + " | ".join(cells_) + " |")
    L.append("")
    return L


def write_chart_one(summary: dict, ax, title: str):
    models = list(summary["models"].keys())
    labels = ["baseline"] + models
    conds = ["A", "B", "C"]
    colors = {"A": "#888888", "B": "#2b7bbb", "C": "#d9a441"}
    base = summary.get("baseline_random", 0)
    x = list(range(len(labels)))
    width = 0.25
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
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("accuracy")
    ax.set_ylim(0, 1.0)
    ax.set_title(title, fontsize=10)
    ax.legend(title="condition", fontsize=8)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.analyze")
    ap.add_argument("--suite", action="append", dest="suites")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    settings = load_settings()
    out_base = RESULTS_DIR / "dryrun" if args.dry_run else RESULTS_DIR

    suite_dirs, notes = discover_suites(include_example=args.dry_run,
                                      names=args.suites)
    for n in notes:
        print(f"note: {n}")
    if not suite_dirs:
        print("analyze: no suites found")
        return 1

    combined = {}
    md_lines = []
    if args.dry_run:
        md_lines.append(f"# EVAL RESULTS\n\n{DRYRUN_BANNER}\n")
    else:
        md_lines.append("# EVAL RESULTS\n")

    for sd in suite_dirs:
        name = sd.name
        raw_path = out_base / name / "raw.jsonl"
        records = load_jsonl(raw_path)[0]
        tasks = load_jsonl(sd / "tasks.jsonl")[0]
        if not records:
            print(f"[{name}] no records at {raw_path}, skipping")
            continue
        summary = analyze_suite(records, tasks, settings)
        summary["dry_run"] = args.dry_run
        combined[name] = summary

        suite_out = out_base / name
        suite_out.mkdir(parents=True, exist_ok=True)
        import json
        (suite_out / "summary.json").write_text(json.dumps(summary, indent=2))
        header = (f"# {name} results"
                  + (f" — {DRYRUN_BANNER}" if args.dry_run else "") + "\n")
        (suite_out / "summary.md").write_text(
            header + "\n".join(suite_markdown(name, summary)))

        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(max(5, 2.0 * len(summary["models"]) + 2), 4))
        t = settings.get("chart_title", "Eval results")
        if args.dry_run:
            t = "DRY RUN — MOCK DATA\n" + t
        write_chart_one(summary, ax,
                        "\n".join(textwrap.wrap(f"{name}: {t}", 70)))
        fig.tight_layout()
        fig.savefig(suite_out / "main_chart.png", dpi=150)
        plt.close(fig)

        md_lines += suite_markdown(name, summary)
        print(f"[{name}] {summary['n_records']} records -> "
              f"{suite_out}/summary.{{json,md}}, main_chart.png")

    if not combined:
        print("analyze: no results found for any suite")
        return 1

    (out_base / "summary.md").write_text("\n".join(md_lines))
    import json
    (out_base / "summary.json").write_text(json.dumps(combined, indent=2))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(combined)
    fig, axes = plt.subplots(1, n, figsize=(max(5, 4.5 * n), 4.5),
                             sharey=True, squeeze=False)
    for ax, (name, summary) in zip(axes[0], combined.items()):
        write_chart_one(summary, ax, f"suite: {name}")
    fig.suptitle("DRY RUN — MOCK DATA\n" if args.dry_run else "" +
                 "\n".join(textwrap.wrap(
                     settings.get("chart_title", "Eval results"), 90)),
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(out_base / "main_chart.png", dpi=150)
    plt.close(fig)
    print(f"combined -> {out_base}/summary.md, {out_base}/summary.json, "
          f"{out_base}/main_chart.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
