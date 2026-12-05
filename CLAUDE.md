# hackathon

Frontier AI Evals Hackathon. Tracks: Coding, Systems and Open, all built in
`knowledge-gap-evals/` (one shared A/B/C harness, three suites). The voice track was
dropped on 2026-12-05.

Before working in `knowledge-gap-evals/`, read its `README_HARNESS.md`, `STATUS.md` and
`BLOCKERS.md`. Log every design choice in `knowledge-gap-evals/DESIGN_DECISIONS.md` as
you make it: what, who decided, why, trade-off.

The other `*-eval/` folders hold the first-pass idea notes for each track. They are
for reference only.

Commit often, with meaningful messages. After each logical change, commit it with a
message that says what changed and why, then `git push` to the private GitHub repo
(`origin/main`). Do not leave work uncommitted at the end of a task. Never commit `.env`
or anything with API keys; `.gitignore` already excludes them.

## Demo frontend (keep it in sync)

The demo UI is the Lovable project "Knowledge Gap"
(https://lovable.dev/projects/40718529-0635-4520-b20a-c964ffdf80ad, Lovable MCP server).
It reads `knowledge-gap-evals/frontend_data/` from this public repo via
raw.githubusercontent.com, falling back to a bundled snapshot.

- The data refreshes by itself. `.github/workflows/frontend-data.yml` re-runs
  `python -m eval.export_frontend` on every push to main that touches
  results/suites/config/eval, and commits `frontend_data/` if anything changed.
  `run_all.sh` also exports on real runs. Commit `frontend_data/` along with results.
- The field contract lives in `tests/test_frontend_contract.py` and mirrors the
  frontend's `src/lib/eval/types.ts`. If you add, remove or rename an exported
  field, bump `SCHEMA_VERSION` in `eval/export_frontend.py`, update the contract
  test, and in the same task send the Lovable project a message that updates
  `types.ts` and `SUPPORTED_SCHEMA_VERSION` (and any UI that shows the field).
  The UI refuses data newer than it supports and falls back to the snapshot.
- New suites, models and categories show up in the UI with no frontend change.
  For new metrics or result files, ask Lovable for the UI in the same task, so
  the frontend never falls behind the eval.
