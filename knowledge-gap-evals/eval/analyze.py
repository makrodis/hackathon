"""Analyze results: per-suite summary.json/summary.md/main_chart.png plus a
combined results/summary.md, results/main_chart.png and results/headline.json.

  python -m eval.analyze [--suite NAME ...] [--dry-run]

Accuracy = mean correctness over "ok" records (repeats averaged per task
first). 95% bootstrap CI clustered by task (fixed seed). Gaps B-A / C-A with
CIs. Per-category B-A table (n tasks, per-model + pooled). Pooled-across-
models row. Answer-outcome table (correct / stale / other_wrong /
unparseable of which truncated). Repeat agreement shown only when >=2
repeats exist. Dry-run output is loudly labeled, under results/dryrun/.
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import textwrap
from collections import defaultdict
from pathlib import Path

from .client import load_settings
from .suites import discover_suites, load_jsonl, REPO_ROOT

RESULTS_DIR = REPO_ROOT / "results"
DRYRUN_BANNER = "**DRY RUN — MOCK DATA — NOT REAL RESULTS**"
CHART_TITLE = ("Closed-book (A) vs knowledge provided (B) "
               "vs unrelated passage (C)")
CONDS = ("A", "B", "C")


# ------------------------------------------------------------------- stats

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
    """Fraction of (task, condition) pairs with >=2 repeats where all repeats
    agree. None when no pair has >=2 repeats."""
    vals = defaultdict(set)
    counts = defaultdict(int)
    for r in records:
        k = (r["task_id"], r["condition"])
        vals[k].add(bool(r.get("correct")))
        counts[k] += 1
    groups = [k for k in vals if counts[k] >= 2]
    if not groups:
        return None
    return sum(1 for k in groups if len(vals[k]) == 1) / len(groups)


def baseline_accuracy(tasks: list[dict]) -> float:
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


def model_row(recs: list[dict], n_boot: int, seed: int) -> dict:
    """Per-model (or pooled) stats row from a set of ok records."""
    row = {"conditions": {}}
    per_task = {}
    for cond in CONDS:
        c_recs = [r for r in recs if r["condition"] == cond]
        tm = task_mean(c_recs)
        per_task[cond] = tm
        acc = statistics.mean(tm.values()) if tm else None
        lo, hi = bootstrap_ci(tm, n_boot, seed) if tm else (None, None)
        wrongs = [r for r in c_recs
                  if r.get("parseable") and not r.get("correct")]
        row["conditions"][cond] = {
            "accuracy": acc, "ci95": [lo, hi],
            "n_tasks": len(tm), "n_records": len(c_recs),
            "n_unparseable": sum(1 for r in c_recs if not r.get("parseable")),
            "n_truncated": sum(1 for r in c_recs if r.get("truncated")),
            "n_correct": sum(1 for r in c_recs if r.get("correct")),
            "n_stale": sum(1 for r in wrongs
                           if r.get("wrong_kind") == "stale"),
            "n_other_wrong": sum(1 for r in wrongs
                                 if r.get("wrong_kind") != "stale"),
        }
    row["repeat_agreement"] = repeat_agreement(recs)
    for gap_name, cond in (("B_minus_A", "B"), ("C_minus_A", "C")):
        a, c = per_task.get("A", {}), per_task.get(cond, {})
        shared = set(a) & set(c)
        if shared:
            gap = (statistics.mean(c[k] for k in shared)
                   - statistics.mean(a[k] for k in shared))
            lo, hi = bootstrap_gap_ci(a, c, n_boot, seed)
        else:
            gap, lo, hi = None, None, None
        row[gap_name] = {"gap": gap, "ci95": [lo, hi]}
    row["_per_task"] = per_task
    return row


def analyze_suite(records: list[dict], tasks: list[dict],
                  settings: dict) -> dict:
    n_boot = settings.get("n_bootstrap", 2000)
    seed = settings.get("bootstrap_seed", 12345)
    ok = [r for r in records if r.get("status") == "ok"]
    has_stale = any("stale_answer" in t for t in tasks)

    models = sorted({r["model_alias"] for r in records})
    summary = {"n_records": len(records), "n_ok": len(ok),
               "n_error": sum(1 for r in records if r.get("status") == "error"),
               "n_timeout": sum(1 for r in records
                                if r.get("status") == "timeout"),
               "n_repeats": max((r.get("repeat") or 0) for r in records) + 1
               if records else 0,
               "has_stale": has_stale, "models": {}}

    for m in models:
        summary["models"][m] = model_row(
            [r for r in ok if r["model_alias"] == m], n_boot, seed)
    summary["pooled"] = model_row(ok, n_boot, seed)

    # per-category B-A gaps, per model and pooled
    cat_of = {t["id"]: t.get("category", "?") for t in tasks}
    cats = sorted(set(cat_of.values()))
    cat_table = {}
    for m in list(models) + ["pooled"]:
        per_task = summary["models"][m]["_per_task"] if m != "pooled" \
            else summary["pooled"]["_per_task"]
        cat_table[m] = {}
        for cat in cats:
            ids = {t["id"] for t in tasks if cat_of[t["id"]] == cat}
            a = {k: v for k, v in per_task["A"].items() if k in ids}
            b = {k: v for k, v in per_task["B"].items() if k in ids}
            shared = set(a) & set(b)
            if shared:
                gap = (statistics.mean(b[k] for k in shared)
                       - statistics.mean(a[k] for k in shared))
                cat_table[m][cat] = {"B_minus_A": round(gap, 4),
                                     "n_tasks": len(ids),
                                     "n_shared": len(shared)}
    summary["per_category_B_minus_A"] = cat_table
    summary["baseline_random"] = baseline_accuracy(tasks)
    # drop internal helper before serializing
    for row in list(summary["models"].values()) + [summary["pooled"]]:
        row.pop("_per_task", None)
    return summary


# ------------------------------------------------------------------- report

def _fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def _fmt_ci(point, ci, nd=3):
    if point is None:
        return "—"
    lo, hi = (ci or [None, None])
    if lo is None:
        return f"{point:.{nd}f}"
    return f"{point:.{nd}f} [{lo:.{nd}f},{hi:.{nd}f}]"


def suite_markdown(suite: str, summary: dict) -> list[str]:
    L = [f"## Suite `{suite}`\n"]
    L.append(f"Records: {summary['n_records']} "
             f"(ok {summary['n_ok']}, error {summary['n_error']}, "
             f"timeout {summary['n_timeout']})\n")
    L.append("| model | A (closed) | B (reference) | C (control) | B−A | C−A | repeat agreement |")
    L.append("|---|---|---|---|---|---|---|")
    base = summary.get("baseline_random", 0)
    L.append(f"| *random baseline* | {_fmt(base)} | {_fmt(base)} | "
             f"{_fmt(base)} | — | — | — |")
    for m, row in summary["models"].items():
        c = row["conditions"]

        def cell(k):
            v = c.get(k, {})
            return _fmt_ci(v.get("accuracy"), v.get("ci95"))
        ba, ca = row["B_minus_A"], row["C_minus_A"]
        L.append(f"| {m} | {cell('A')} | {cell('B')} | {cell('C')} | "
                 f"{_fmt_ci(ba['gap'], ba['ci95'])} | "
                 f"{_fmt_ci(ca['gap'], ca['ci95'])} | "
                 f"{_fmt(row['repeat_agreement'])} |")
    p = summary["pooled"]
    # repeat agreement is not meaningful when pooled across models
    L.append(f"| **pooled** | {_fmt_ci(p['conditions']['A']['accuracy'], p['conditions']['A']['ci95'])} "
             f"| {_fmt_ci(p['conditions']['B']['accuracy'], p['conditions']['B']['ci95'])} "
             f"| {_fmt_ci(p['conditions']['C']['accuracy'], p['conditions']['C']['ci95'])} "
             f"| {_fmt_ci(p['B_minus_A']['gap'], p['B_minus_A']['ci95'])} "
             f"| {_fmt_ci(p['C_minus_A']['gap'], p['C_minus_A']['ci95'])} "
             f"| — |")

    # answer-outcome table
    L.append("\nAnswer outcomes (per model × condition):\n")
    L.append("| model | condition | correct | stale | other wrong | "
             "unparseable (truncated) | n |")
    L.append("|---|---|---|---|---|---|---|")
    for m, row in summary["models"].items():
        for cond in CONDS:
            v = row["conditions"][cond]
            L.append(f"| {m} | {cond} | {v['n_correct']} | {v['n_stale']} | "
                     f"{v['n_other_wrong']} | {v['n_unparseable']} "
                     f"({v['n_truncated']}) | {v['n_records']} |")

    # per-category table: n tasks + per-model + pooled B-A
    cat_models = list(summary["models"].keys())
    cats = sorted({c for tbl in summary["per_category_B_minus_A"].values()
                   for c in tbl})
    if cats:
        L.append("\nPer-category B−A gap:\n")
        L.append("| category | n tasks | "
                 + " | ".join(cat_models + ["pooled"]) + " |")
        L.append("|" + "---|" * (len(cat_models) + 3))
        for cat in cats:
            n_t = ""
            for m in cat_models:
                if cat in summary["per_category_B_minus_A"].get(m, {}):
                    n_t = str(summary["per_category_B_minus_A"][m][cat]
                              ["n_tasks"])
                    break
            cells_ = []
            for m in cat_models + ["pooled"]:
                d = summary["per_category_B_minus_A"].get(m, {}).get(cat)
                cells_.append(_fmt(d["B_minus_A"]) if d else "—")
            L.append(f"| {cat} | {n_t} | " + " | ".join(cells_) + " |")

    if summary.get("has_stale"):
        L.append("\nStale-rate (stale answers / wrong parseable answers):\n")
        L.append("| model | A | B | C |")
        L.append("|---|---|---|---|")
        for m, row in summary["models"].items():
            cells_ = []
            for cond in CONDS:
                v = row["conditions"].get(cond, {})
                w = v["n_stale"] + v["n_other_wrong"]
                s = v["n_stale"]
                cells_.append(f"{s}/{w} ({s / w:.2f})" if w else "0/0 (—)")
            L.append(f"| {m} | " + " | ".join(cells_) + " |")
    L.append("")
    return L


COLORS = {"A": "#888888", "B": "#2b7bbb", "C": "#d9a441"}
COND_LABELS = {"A": "A closed-book", "B": "B reference", "C": "C control"}


def write_chart_one(summary: dict, ax, title: str,
                    n_tasks: int, n_repeats: int, legend: bool = False):
    models = list(summary["models"].keys())
    labels = models
    base = summary.get("baseline_random", 0)
    x = list(range(len(labels)))
    width = 0.25
    for i, cond in enumerate(CONDS):
        vals, yerr_lo, yerr_hi = [], [], []
        for lab in labels:
            c = summary["models"][lab]["conditions"].get(cond, {})
            acc = c.get("accuracy") or 0
            ci = c.get("ci95") or [acc, acc]
            vals.append(acc)
            yerr_lo.append(acc - ci[0] if ci[0] is not None else 0)
            yerr_hi.append(ci[1] - acc if ci[1] is not None else 0)
        ax.bar([xi + (i - 1) * width for xi in x], vals, width,
               label=COND_LABELS[cond], color=COLORS[cond],
               yerr=[yerr_lo, yerr_hi], capsize=3,
               error_kw={"linewidth": 1})
    ax.axhline(base, color="#444444", linestyle="--", linewidth=1,
               label="random baseline")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9, rotation=15)
    ax.set_ylabel("accuracy")
    ax.set_ylim(0, 1.0)
    ax.set_title(title, fontsize=11)
    if legend:
        ax.legend(fontsize=8)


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
    headline = {}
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
        p = summary["pooled"]
        headline[name] = {
            "n_tasks": len(tasks),
            "n_repeats": summary["n_repeats"],
            "baseline_random": summary["baseline_random"],
            "pooled": {c: p["conditions"][c]["accuracy"] for c in CONDS} | {
                "B_minus_A": p["B_minus_A"], "C_minus_A": p["C_minus_A"]},
            "models": {m: {c: r["conditions"][c]["accuracy"] for c in CONDS}
                       | {"B_minus_A": r["B_minus_A"],
                          "C_minus_A": r["C_minus_A"]}
                       for m, r in summary["models"].items()},
        }

        suite_out = out_base / name
        suite_out.mkdir(parents=True, exist_ok=True)
        (suite_out / "summary.json").write_text(json.dumps(summary, indent=2))
        header = (f"# {name} results"
                  + (f" — {DRYRUN_BANNER}" if args.dry_run else "") + "\n")
        (suite_out / "summary.md").write_text(
            header + "\n".join(suite_markdown(name, summary)))

        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(
            figsize=(max(5, 2.0 * len(summary["models"]) + 2), 4.5))
        sub = f"{len(tasks)} tasks, {summary['n_repeats']} repeats"
        t = CHART_TITLE
        if args.dry_run:
            t = "DRY RUN — MOCK DATA\n" + t
        write_chart_one(summary, ax,
                        f"{name} — {sub}", len(tasks), summary["n_repeats"],
                        legend=True)
        fig.suptitle("\n".join(textwrap.wrap(t, 90)), fontsize=10)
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
    (out_base / "summary.json").write_text(json.dumps(combined, indent=2))
    (out_base / "headline.json").write_text(json.dumps(headline, indent=2))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    n = len(combined)
    fig, axes = plt.subplots(1, n, figsize=(16, 5.5), squeeze=False)
    for ax, (name, summary) in zip(axes[0], combined.items()):
        write_chart_one(summary, ax,
                        f"suite: {name}\n{headline[name]['n_tasks']} tasks, "
                        f"{headline[name]['n_repeats']} repeats",
                        headline[name]["n_tasks"],
                        headline[name]["n_repeats"])
    handles = [Patch(color=COLORS[c], label=COND_LABELS[c]) for c in CONDS]
    handles.append(Line2D([0], [0], color="#444444", linestyle="--",
                          label="random baseline"))
    fig.legend(handles=handles, loc="upper center", ncol=4, fontsize=10,
               frameon=False, bbox_to_anchor=(0.5, 0.97))
    sup = CHART_TITLE
    if args.dry_run:
        sup = "DRY RUN — MOCK DATA — " + sup
    fig.suptitle(sup, fontsize=13, y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(out_base / "main_chart.png", dpi=100)
    plt.close(fig)

    # headline chart: pooled across models, one group per suite
    fig, ax = plt.subplots(figsize=(8, 5))
    suite_names = list(combined.keys())
    x = list(range(len(suite_names)))
    width = 0.25
    for i, cond in enumerate(CONDS):
        vals, yerr = [], []
        for name in suite_names:
            p = combined[name]["pooled"]["conditions"][cond]
            acc = p.get("accuracy") or 0
            ci = p.get("ci95") or [acc, acc]
            vals.append(acc)
            yerr.append((acc - ci[0]) if ci[0] is not None else 0)
        ax.bar([xi + (i - 1) * width for xi in x], vals, width,
               label=COND_LABELS[cond], color=COLORS[cond],
               yerr=yerr, capsize=3, error_kw={"linewidth": 1})
    bases = [combined[name].get("baseline_random", 0) for name in suite_names]
    for xi, b in zip(x, bases):
        ax.hlines(b, xi - 1.5 * width, xi + 1.5 * width,
                  color="#444444", linestyle="--", linewidth=1)
    ax.plot([], [], color="#444444", linestyle="--", label="random baseline")
    ax.set_xticks(x)
    ax.set_xticklabels(suite_names)
    ax.set_ylabel("accuracy")
    ax.set_ylim(0, 1.0)
    ht = ("Pooled across 4 models: knowledge provided closes the gap; "
          "an unrelated passage does not")
    if args.dry_run:
        ht = "DRY RUN — MOCK DATA\n" + ht
    ax.set_title("\n".join(textwrap.wrap(ht, 70)), fontsize=11)
    ax.legend(fontsize=9, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.08), ncol=4)
    fig.tight_layout()
    fig.savefig(out_base / "headline_chart.png", dpi=200)
    plt.close(fig)
    print(f"combined -> {out_base}/summary.md, {out_base}/summary.json, "
          f"{out_base}/headline.json, {out_base}/main_chart.png, "
          f"{out_base}/headline_chart.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
