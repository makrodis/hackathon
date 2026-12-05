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
