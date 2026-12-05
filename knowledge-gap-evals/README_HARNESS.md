# knowledge-gap eval harness

Prove models fail tasks from missing **knowledge**, not reasoning. Every task
runs in 3 conditions:

- **A** closed-book: task only
- **B** task + short reference passage (facts/procedure, never the literal answer)
- **C** task + unrelated control passage of similar length

Headline metric = **B−A** gap. **C−A** shows extra context alone doesn't help.
`stale_answer` tagging shows when failures are outdated knowledge rather than
ignorance. See `docs/TASK_FORMAT.md` for the task schema and authoring rules.

## Quick start

```sh
pip install -r requirements.txt        # or: uv venv .venv && uv pip install -r requirements.txt
./run_all.sh --dry-run                 # mock model, no keys -> results/dryrun/
./run_all.sh --dry-run --pilot         # 10 tasks/suite, 1 repeat
cp .env.example .env                   # fill in keys
./run_all.sh                           # real run, all non-example suites
./run_all.sh --suite coding --suite open
```

## Layout

- `suites/<suite>/tasks.jsonl` + `control_pool.jsonl` — one suite per dir;
  `suites/example/` holds 3 toy tasks (excluded from real runs by default)
- `config/models.json` — `[{alias, model_env, base_url_env, price_per_mtok_in,
  price_per_mtok_out}]`; model id and base URL come from env vars; a model
  whose env vars are unset is skipped with a warning
- `config/settings.json` — temperature 0.7, max_tokens 4096, repeats 2,
  budget_usd **per suite** (60), etc.
- `eval/` — prompts / client / suites / run / score / analyze / validate /
  export_valkyrie
- `results/<suite>/` — raw.jsonl, spend.jsonl, summary.{json,md},
  main_chart.png; plus combined `results/summary.md`, `results/summary.json`,
  `results/main_chart.png` (one panel per suite)
- `tests/test_score.py` — `python -m unittest`

## Mechanics worth knowing

- Records append to `raw.jsonl` with flush+fsync; killed runs resume by
  skipping keys already present.
- `status` is `ok | error | timeout`; errors/timeouts are never scored as
  wrong.
- `truncated: true` on records where `finish_reason == "length"`; an empty
  response is unparseable even if `reasoning_content` contains an answer.
- Unparseable = wrong, counted separately. Wrong parseable answers are
  classified `stale` (match `stale_answer`) vs `other_wrong`.
- A suite that fails JSON parsing or validation is skipped with a clear
  message; other suites continue.
- Dry-run results are quarantined under `results/dryrun/` and labeled
  "DRY RUN — MOCK DATA" everywhere.
- `python -m eval.export_valkyrie` is a stub pending Valkyrie dataset docs.
