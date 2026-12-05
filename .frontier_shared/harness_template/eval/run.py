"""Run the eval: one JSON record per (task, model, condition, repeat).

  python -m eval.run [--dry-run] [--models a,b] [--conditions A,B,C]
                     [--limit N] [--repeats K] [--concurrency N]
                     [--out results/raw.jsonl]

Appends each record immediately (flush+fsync) so a killed run can resume:
keys already present in --out are skipped. Records:
  {task_id, category, model_alias, model, condition, repeat, status,
   response, parsed, correct, parseable, usage, latency_s, ...}
status: "ok" | "error" | "timeout" (error/timeout are never scored).

Spend log: results/spend.jsonl (one line per call, est_usd from
config/settings.json price_per_mtok). Aborts if cumulative est_usd
exceeds budget_usd.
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
from . import prompts, score

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"

_write_lock = threading.Lock()
_budget_lock = threading.Lock()
_spend_total = {"usd": 0.0}
_abort = {"flag": False, "reason": ""}


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _write_lock:
        with open(path, "a") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())


def word_count(text: str) -> int:
    return len((text or "").split())


def pick_control(task: dict, pool: list[dict]) -> dict | None:
    """Pick the control-pool passage closest in word count to the
    reference passage. Deterministic tie-break by pool id."""
    if task.get("control_passage"):
        return {"id": "inline", "text": task["control_passage"]}
    if not pool:
        return None
    ref_wc = word_count(task.get("reference_passage", ""))
    return min(pool, key=lambda p: (abs(word_count(p["text"]) - ref_wc), p["id"]))


def passage_for(task: dict, condition: str, pool: list[dict]) -> str | None:
    if condition == "A":
        return None
    if condition == "B":
        return task.get("reference_passage")
    ctrl = pick_control(task, pool)
    return ctrl["text"] if ctrl else None


def est_cost(model_cfg: dict, usage: dict) -> float:
    pin = usage.get("prompt_tokens") or 0
    pout = usage.get("completion_tokens") or 0
    return (pin * model_cfg.get("price_per_mtok_in", 0)
            + pout * model_cfg.get("price_per_mtok_out", 0)) / 1_000_000


def run_one(task, model_cfg, condition, repeat, passage, settings,
            dry_run, token, seed_base):
    key = (task["id"], model_cfg["alias"], condition, repeat)
    messages = prompts.build_messages(task, condition, passage)
    record = {
        "task_id": task["id"],
        "category": task.get("category"),
        "model_alias": model_cfg["alias"],
        "condition": condition,
        "repeat": repeat,
    }
    try:
        if dry_run:
            seed = int(hashlib.sha256(
                f"{seed_base}|{task['id']}|{model_cfg['alias']}|{condition}|{repeat}"
                .encode()).hexdigest()[:8], 16)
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
    record.update(
        status="ok",
        model=result["model"],
        response=result["raw_content"],
        parsed=scored["parsed"],
        correct=scored["correct"],
        parseable=scored["parseable"],
        usage=result["usage"],
        latency_s=result["latency_s"],
    )
    return record, result["usage"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.run")
    ap.add_argument("--dry-run", action="store_true",
                    help="mock model, no keys needed; output stays labeled")
    ap.add_argument("--models", help="comma-separated aliases (default: all; "
                                     "dry-run default: mock)")
    ap.add_argument("--conditions", default="A,B,C")
    ap.add_argument("--limit", type=int, help="max tasks")
    ap.add_argument("--repeats", type=int, help="override settings.repeats")
    ap.add_argument("--concurrency", type=int, help="worker threads")
    ap.add_argument("--out", help="output jsonl path")
    ap.add_argument("--tasks", help="tasks.jsonl path")
    args = ap.parse_args(argv)

    client_mod.load_dotenv()
    settings = client_mod.load_settings()
    repeats = args.repeats or settings.get("repeats", 2)
    conditions = [c.strip().upper() for c in args.conditions.split(",") if c.strip()]
    for c in conditions:
        if c not in prompts.CONDITIONS:
            ap.error(f"unknown condition {c!r}; use A,B,C")

    tasks_path = Path(args.tasks) if args.tasks else REPO_ROOT / "tasks" / "tasks.jsonl"
    pool_path = tasks_path.parent / "control_pool.jsonl"
    tasks = load_jsonl(tasks_path)
    if args.limit:
        tasks = tasks[: args.limit]
    pool = load_jsonl(pool_path)

    if args.dry_run:
        models = [{"alias": a, "model": "mock-model", "model_env": "",
                   "base_url_env": "", "price_per_mtok_in": 0.0,
                   "price_per_mtok_out": 0.0}
                  for a in (args.models.split(",") if args.models else ["mock"])]
        out_dir = RESULTS_DIR / "dryrun"
    else:
        models = client_mod.load_models()
        if args.models:
            want = {m.strip() for m in args.models.split(",")}
            models = [m for m in models if m["alias"] in want]
        out_dir = RESULTS_DIR

    out_path = Path(args.out) if args.out else out_dir / "raw.jsonl"
    spend_path = out_dir / "spend.jsonl"

    if not args.dry_run:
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
    else:
        token = None
        for m in models:
            m["_resolved_model"] = m["model"]

    done = {(r["task_id"], r["model_alias"], r["condition"], r["repeat"])
            for r in load_jsonl(out_path)}
    for r in load_jsonl(spend_path):
        _spend_total["usd"] += r.get("est_usd", 0.0)
    budget = settings.get("budget_usd", 30)

    jobs = []
    for task in tasks:
        for m in models:
            for cond in conditions:
                for rep in range(repeats):
                    if (task["id"], m["alias"], cond, rep) in done:
                        continue
                    passage = passage_for(task, cond, pool)
                    jobs.append((task, m, cond, rep, passage))

    if args.dry_run:
        print("*** DRY RUN — MOCK MODEL, results are not real ***")
    print(f"{len(jobs)} calls to make ({len(done)} already done, resumable). "
          f"Budget ${budget}; spent so far ${_spend_total['usd']:.4f}.")

    n_workers = args.concurrency or settings.get("concurrency", 8)
    seed_base = settings.get("bootstrap_seed", 0)
    completed = 0
    try:
        with ThreadPoolExecutor(max_workers=n_workers) as ex:
            futs = {
                ex.submit(run_one, t, m, c, r, p, settings, args.dry_run,
                          token, seed_base): (t, m, c, r)
                for (t, m, c, r, p) in jobs
            }
            for fut in as_completed(futs):
                if _abort["flag"]:
                    break
                _t, m_cfg, _c, _r = futs[fut]
                record, usage = fut.result()
                append_jsonl(out_path, record)
                cost = est_cost(m_cfg, usage or {})
                append_jsonl(spend_path, {
                    "task_id": record["task_id"],
                    "model_alias": record["model_alias"],
                    "condition": record["condition"],
                    "repeat": record["repeat"],
                    "status": record["status"],
                    "usage": usage or {},
                    "est_usd": round(cost, 6),
                })
                with _budget_lock:
                    _spend_total["usd"] += cost
                    if _spend_total["usd"] > budget:
                        _abort["flag"] = True
                        _abort["reason"] = (
                            f"budget exceeded: ${_spend_total['usd']:.4f} > ${budget}")
                completed += 1
                if completed % 20 == 0:
                    print(f"  {completed}/{len(jobs)} done, "
                          f"spent ${_spend_total['usd']:.4f}")
    except KeyboardInterrupt:
        print("\nInterrupted — progress is saved; rerun to resume.")
        return 130

    if _abort["flag"]:
        print(f"ABORTED: {_abort['reason']}", file=sys.stderr)
        return 3
    print(f"Done. {completed} new records -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
