# Status

_Last updated: 15:28 ET_

## Done
- Idea research for all 8 tracks (`ideas/`); picked Coding / Systems / Open (`DESIGN_DECISIONS.md` D1-D2).
- Harness at repo root: A/B/C runner, scorer, analysis, chart, dry-run, resume, spend log (29 unit tests pass).
- Modal Model APIs live: Kimi K3.1 Pro, GLM 5.4, DeepSeek V4.1 Flash 1017, Inkling 2 Small (env `hack`).
- Suites: **systems 35 tasks** verified, **open 35 tasks** verified. Coding still being written.
- Pilot v1 (10 tasks/suite, 1 repeat, 4 models) in `results/pilot_v1/`, spend $0.35.

## Pilot v1 numbers (actual run, `results/pilot_v1/summary.md`)
| suite | model | A | B | C |
|---|---|---|---|---|
| open | kimi-k3.1-pro | 0.50 | 1.00 | 0.30 |
| open | glm-5.4 | 0.10 | 0.80 | 0.00 |
| open | deepseek-v4.1-flash | 0.20 | 1.00 | 0.20 |
| open | inkling-2-small | 0.50 | 1.00 | 0.40 |
| systems | kimi-k3.1-pro | 0.80 | 1.00 | 0.70 |
| systems | glm-5.4 | 0.80 | 1.00 | 0.70 |
| systems | deepseek-v4.1-flash | 0.70 | 1.00 | 0.80 |
| systems | inkling-2-small | 0.80 | 1.00 | 0.80 |

## Running
- Full run, systems + open: 35 tasks x 4 models x 3 conditions x 3 repeats (started 15:25).
- Coding suite build; harness analysis upgrades; demo video pipeline.

## Decisions log (since last update)
- 15:20 Models: Kimi K3.1 Pro, GLM 5.4, DeepSeek V4.1 Flash 1017, Inkling 2 Small (the four Model APIs created in the workspace). Allowed proxy token for env `hack` (user approved).
- 15:22 `reasoning_effort=low` for all models (fixed setting; supported by all four; keeps cost and latency down).
- 15:24 Pilot showed DeepSeek hitting max_tokens=4096 on 10/20 closed-book open tasks (reasoning loops while trying to recall). Raised max_tokens to 8192 for all models, timeout 300 s; pilot archived as `results/pilot_v1`, full run starts clean.
- 15:24 Repeats 3 (calls are cheap: ~$0.01-0.02 per task across 4 models).
- 15:24 Systems first 10 tasks closed-book 70-80%: within the 0-90 target; full set includes harder `recent_changes` items, kept as is.

## Blockers
- Public GitHub repo for submission (BLOCKERS.md #4); demo upload (#5). Portal pages unread (#3).
