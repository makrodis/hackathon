"""Run the eval: one JSON record per (suite, task, model, condition, repeat).

  python -m eval.run [--dry-run] [--suite NAME ...] [--models a,b]
                     [--conditions A,B,C] [--limit N] [--max-tasks-per-suite N]
                     [--repeats K] [--concurrency N]

Default suites: every suites/*/ containing tasks.jsonl except 'example'
(--dry-run default includes it). A suite whose tasks.jsonl fails to parse
or validate is skipped with a clear message; other suites continue.

Per-suite output: results/<suite>/raw.jsonl + spend.jsonl
(dry-run: results/dryrun/<suite>/...). Records append with flush+fsync;
on restart keys already present are skipped (resumable).

status: "ok" | "error" | "timeout" (error/timeout are never scored).
budget_usd is per suite; exceeding it aborts remaining calls in that suite.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import client as client_mod
from . import prompts, score, suites, validate

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"

_write_lock = threading.Lock()
_budget_lock = threading.Lock()
_spend = {}          # suite -> cumulative est_usd (loaded from spend.jsonl)
_aborted = set()     # suites over budget


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _write_lock:
        with open(path, "a") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())


def est_cost(model_cfg: dict, usage: dict) -> float:
    pin = usage.get("prompt_tokens") or 0
    pout = usage.get("completion_tokens") or 0
    return (pin * model_cfg.get("price_per_mtok_in", 0)
            + pout * model_cfg.get("price_per_mtok_out", 0)) / 1_000_000


def run_one(task, model_cfg, condition, repeat, passage, settings,
            dry_run, token, seed_base, suite):
    messages = prompts.build_messages(task, condition, passage)
    record = {
        "suite": suite,
        "task_id": task["id"],
        "category": task.get("category"),
        "model_alias": model_cfg["alias"],
        "condition": condition,
        "repeat": repeat,
    }
    try:
        if dry_run:
            seed = int(hashlib.sha256(
                f"{seed_base}|{suite}|{task['id']}|{model_cfg['alias']}"
                f"|{condition}|{repeat}".encode()).hexdigest()[:8], 16)
            result = client_mod.mock_completion(task, condition, messages, seed, settings)
        else:
            result = client_mod.chat_completion(
                os.environ[model_cfg["base_url_env"]],
                model_cfg["_resolved_model"], messages, settings, token)
    except client_mod.ApiTimeout as e:
        record.update(status="timeout", error=str(e))
        return record, None
    except client_mod.ApiError as e:
        record.update(status="error", error=str(e))
        return record, None
    except Exception as e:  # noqa: BLE001 - record, don't crash the run
        record.update(status="error", error=f"{type(e).__name__}: {e}")
        return record, None

    scored = score.score_response(result["content"], task)
    truncated = result.get("finish_reason") == "length"
    record.update(
        status="ok",
        model=result["model"],
        response=result["raw_content"],
        parsed=scored["parsed"],
        correct=scored["correct"],
        parseable=scored["parseable"],
        wrong_kind=scored.get("wrong_kind"),
        truncated=truncated,
        finish_reason=result.get("finish_reason"),
        reasoning_len=result.get("reasoning_len"),
        usage=result["usage"],
        latency_s=result["latency_s"],
    )
    return record, result["usage"]


def run_suite(suite_dir: Path, models, conditions, repeats, settings,
              dry_run, token, out_base: Path, max_tasks: int | None,
              concurrency: int, retry_errors: bool = False) -> int:
    """Run one suite; return count of new records."""
    name = suite_dir.name
    tasks, pool, errors = suites.load_suite(suite_dir)
    if errors:
        print(f"SKIPPING suite {name!r}: {len(errors)} load error(s):",
              file=sys.stderr)
        for e in errors[:5]:
            print(f"  {e}", file=sys.stderr)
        return 0
    # In scoring runs, unverified tasks are excluded (not scored); in
    # dry-run they are kept and only warned about.
    if not dry_run:
        unver = [t for t in tasks if t.get("verified") is not True]
        for t in unver:
            print(f"  [{name}] dropping unverified task {t.get('id')}")
        tasks = [t for t in tasks if t.get("verified") is True]
    v_errors, v_warnings = validate.check_tasks(tasks, pool, dry_run=dry_run)
    for w in v_warnings[:10]:
        print(f"  warn[{name}]: {w}")
    if v_errors:
        print(f"SKIPPING suite {name!r}: {len(v_errors)} validation error(s):",
              file=sys.stderr)
        for e in v_errors[:8]:
            print(f"  {e}", file=sys.stderr)
        return 0
    if not tasks:
        print(f"skipping suite {name!r}: no tasks")
        return 0
    if max_tasks:
        tasks = tasks[:max_tasks]

    out_path = out_base / name / "raw.jsonl"
    spend_path = out_base / name / "spend.jsonl"
    budget = settings.get("budget_usd", 60)
    _spend.setdefault(name, 0.0)
    for r in suites.load_jsonl(spend_path)[0]:
        _spend[name] += r.get("est_usd", 0.0)

    existing = suites.load_jsonl(out_path)[0]
    if retry_errors and any(r.get("status") != "ok" for r in existing):
        keep = [r for r in existing if r.get("status") == "ok"]
        print(f"[{name}] retry-errors: dropping {len(existing) - len(keep)} error/timeout records")
        tmp = out_path.with_suffix(".jsonl.tmp")
        with open(tmp, "w") as f:
            for r in keep:
                f.write(json.dumps(r) + "\n")
        os.replace(tmp, out_path)
        existing = keep
    done = {(r["task_id"], r["model_alias"], r["condition"], r["repeat"])
            for r in existing}

    jobs = []
    for task in tasks:
        for m in models:
            for cond in conditions:
                for rep in range(repeats):
                    if (task["id"], m["alias"], cond, rep) in done:
                        continue
                    jobs.append((task, m, cond, rep,
                                 suites.passage_for(task, cond, pool)))

    print(f"[{name}] {len(jobs)} calls ({len(done)} done, resumable). "
          f"Budget ${budget}; spent ${_spend[name]:.4f}.")
    if not jobs:
        return 0

    seed_base = settings.get("bootstrap_seed", 0)
    completed = 0
    try:
        with ThreadPoolExecutor(max_workers=concurrency) as ex:
            futs = {
                ex.submit(run_one, t, m, c, r, p, settings, dry_run, token,
                          seed_base, name): (t, m, c, r)
                for (t, m, c, r, p) in jobs
            }
            for fut in as_completed(futs):
                if name in _aborted:
                    break
                _t, m_cfg, _c, _r = futs[fut]
                record, usage = fut.result()
                append_jsonl(out_path, record)
                cost = est_cost(m_cfg, usage or {})
                append_jsonl(spend_path, {
                    "suite": name,
                    "task_id": record["task_id"],
                    "model_alias": record["model_alias"],
                    "condition": record["condition"],
                    "repeat": record["repeat"],
                    "status": record["status"],
                    "usage": usage or {},
                    "est_usd": round(cost, 6),
                })
                with _budget_lock:
                    _spend[name] += cost
                    if _spend[name] > budget:
                        _aborted.add(name)
                completed += 1
                if completed % 20 == 0:
                    print(f"  [{name}] {completed}/{len(jobs)} done, "
                          f"spent ${_spend[name]:.4f}")
    except KeyboardInterrupt:
        print(f"\nInterrupted — progress for suite {name!r} saved; "
              "rerun to resume.")
        raise

    if name in _aborted:
        print(f"[{name}] ABORTED: per-suite budget exceeded "
              f"(${_spend[name]:.4f} > ${budget})", file=sys.stderr)
    else:
        print(f"[{name}] done: {completed} new records -> {out_path}")
    return completed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.run")
    ap.add_argument("--dry-run", action="store_true",
                    help="mock model, no keys needed; output stays labeled")
    ap.add_argument("--suite", action="append", dest="suites",
                    help="suite name (repeatable; default: all except "
                         "'example', or all incl. it under --dry-run)")
    ap.add_argument("--models", help="comma-separated aliases (default: all; "
                                     "dry-run default: mock)")
    ap.add_argument("--conditions", default="A,B,C")
    ap.add_argument("--limit", type=int, help="alias for --max-tasks-per-suite")
    ap.add_argument("--max-tasks-per-suite", type=int)
    ap.add_argument("--repeats", type=int, help="override settings.repeats")
    ap.add_argument("--concurrency", type=int, help="worker threads")
    ap.add_argument("--retry-errors", action="store_true",
                    help="drop error/timeout records and re-run those calls")
    args = ap.parse_args(argv)

    client_mod.load_dotenv()
    settings = client_mod.load_settings()
    repeats = args.repeats or settings.get("repeats", 2)
    max_tasks = args.max_tasks_per_suite or args.limit
    conditions = [c.strip().upper() for c in args.conditions.split(",") if c.strip()]
    for c in conditions:
        if c not in prompts.CONDITIONS:
            ap.error(f"unknown condition {c!r}; use A,B,C")

    if args.dry_run:
        models = [{"alias": a, "model": "mock-model", "model_env": "",
                   "base_url_env": "", "price_per_mtok_in": 0.0,
                   "price_per_mtok_out": 0.0,
                   "_resolved_model": "mock-model"}
                  for a in (args.models.split(",") if args.models else ["mock"])]
        out_base = RESULTS_DIR / "dryrun"
        token = None
    else:
        models = client_mod.load_models()
        if args.models:
            want = {m.strip() for m in args.models.split(",")}
            models = [m for m in models if m["alias"] in want]
        out_base = RESULTS_DIR
        token = client_mod.get_bearer_token()
        if not token:
            print("ERROR: no auth token. Set MODAL_PROXY_TOKEN or "
                  "MODAL_PROXY_TOKEN_ID + MODAL_PROXY_TOKEN_SECRET in .env",
                  file=sys.stderr)
            return 2
        active = []
        for m in models:
            missing = [v for v in (m.get("model_env"), m.get("base_url_env"))
                       if v and not os.environ.get(v)]
            if missing:
                print(f"WARNING: skipping model {m['alias']!r}: env var(s) "
                      f"{', '.join(missing)} not set.", file=sys.stderr)
                continue
            m["_resolved_model"] = os.environ[m["model_env"]]
            active.append(m)
        models = active
        if not models:
            print("ERROR: no models have their env vars set.", file=sys.stderr)
            return 2

    suite_dirs, notes = suites.discover_suites(
        include_example=args.dry_run, names=args.suites)
    for n in notes:
        print(f"note: {n}")
    if not suite_dirs:
        print("ERROR: no suites to run.", file=sys.stderr)
        return 2

    if args.dry_run:
        print("*** DRY RUN — MOCK MODEL, results are not real ***")

    concurrency = args.concurrency or settings.get("concurrency", 8)
    total = 0
    try:
        for sd in suite_dirs:
            total += run_suite(sd, models, conditions, repeats, settings,
                               args.dry_run, token, out_base, max_tasks,
                               concurrency, args.retry_errors)
    except KeyboardInterrupt:
        return 130
    print(f"All done. {total} new records -> {out_base}/<suite>/raw.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
