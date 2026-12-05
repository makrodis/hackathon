# Suite build brief — Frontier AI Evals Hackathon (deadline: everything final 5:45 PM ET today)

Repo: /Users/markusbeasley/Documents/School/random_cs/hackathon/knowledge-gap-evals (ONE repo, 3 suites).
You own ONLY suites/<YOUR_SUITE>/. Read first: docs/TASK_FORMAT.md (schema + rules, mandatory) and
suites/<YOUR_SUITE>/IDEA.md (your idea). A shared harness (eval/, run_all.sh) is being built by someone
else at the repo root right now; do not edit it. Never touch other suites, other directories, or push.
Git: commit only your folder: `git add suites/<YOUR_SUITE> && git commit -m "..."`. If .git/index.lock
exists, wait 2s and retry. Never `git add -A`. Commit after each milestone with a meaningful message.

THESIS: models fail these tasks for lack of specific knowledge, not reasoning. Condition B's passage gives
the rule/fact, not the answer; the model must still apply it. Closed-book target: 0-90% for strong models
(frontier open-weights like Kimi K3.1 Pro / Qwen3.8-Max, and small ones like GLM 5.3 Flash).

MILESTONES (wall clock, ET):
- 15:50 PILOT: 10 tasks in suites/<S>/tasks.jsonl spanning all categories, each with source_url verified by
  you opening the page (webfetch), reference_passage, stale_answer where applicable, control_pool.jsonl
  (8+ passages). Run an INDEPENDENT verification subagent (fresh, give it only question/choices/source_url,
  NOT the gold) and record verification.jsonl; drop/fix disagreements; set verified=true only on agreement.
  Commit "Add <S> pilot tasks (10, verified)".
- 16:40 FULL: grow to 25-35 tasks total (quality over count; cut rather than ship weak items). Same
  verification for every new task. Re-read every task: cut ambiguous or guessable ones. Leak check: no gold
  verbatim in the passage. Commit.
- 16:50 Write suites/<S>/SOURCES.md (table: id, category, source title+URL, what fact) and
  suites/<S>/README_SECTION.md: what it measures, why existing evals in this track miss it (cite the track's
  listed evals), knowledge categories, example task (one per category), how answers were sourced and
  verified, known limitations. NO result numbers (results are filled in later from actual runs only).
  Commit. Then reply with a short report: task count per category, verification agreement count, dropped
  tasks + why, anything unresolved.

Use your own subagents for parallel task writing / verification if useful. Only read web pages; never sign
up/log in/submit. If a source is paywalled, cite a public official page instead or drop the task.
Difficulty heuristics: prefer facts that are (a) changed in 2024-2026, (b) exact numbers/identifiers models
round or confuse, (c) niche-but-official. Include the commonly-memorised wrong value as a distractor/
stale_answer. Avoid trivia nobody needs at work: each task is a real work decision.
