# knowledge-gap eval harness (TEMPLATE)

Prove models fail tasks from missing **knowledge**, not reasoning. Every task
runs in 3 conditions:

- **A** closed-book: task only
- **B** task + short reference passage (facts/procedure, never the literal answer)
- **C** task + unrelated control passage of similar length

Headline metric = **B−A** gap. **C−A** shows extra context alone doesn't help.

## Quick start

```sh
pip install -r requirements.txt        # or: uv venv .venv && uv pip install -r requirements.txt
./run_all.sh --dry-run                 # mock model, no keys, writes results/dryrun/
cp .env.example .env                   # fill in keys
./run_all.sh                           # real run -> results/
```

## Layout

- `tasks/tasks.jsonl` — one task per line (see schema in `eval/validate.py`)
- `tasks/control_pool.jsonl` — neutral passages for condition C
- `config/models.json` — `[{alias, model_env, base_url_env, price_per_mtok_in, price_per_mtok_out}]`
- `config/settings.json` — temperature, max_tokens, repeats, budget_usd, etc.
- `eval/` — prompts / client / run / score / analyze / validate / export_valkyrie
- `results/` — raw.jsonl, spend.jsonl, summary.{json,md}, main_chart.png
- `tests/test_score.py` — `python -m unittest`

## Task schema

```json
{"id","category","question","answer_type": "choice|number|exact|set",
 "choices" (choice only),"gold" (string | list of aliases | number),
 "tolerance" (number only, optional),"reference_passage",
 "control_passage" (optional),"source_url","source_title",
 "verified": true, "notes"}
```

## Rules for task authors

- `reference_passage` must contain the *knowledge* needed, never the literal
  answer string — `python -m eval.validate` runs the leak check.
- `verified` must be `true` for a task to count in scoring runs.
- `source_url` is mandatory — every claim needs a citation.
- Runs are resumable: killed runs skip keys already in raw.jsonl.
- Errors/timeouts are recorded separately and never scored as wrong.
- Dry-run output is quarantined under `results/dryrun/` and labeled
  "DRY RUN — MOCK DATA" so it can never be confused with real results.
