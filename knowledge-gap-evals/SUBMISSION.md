# Submission form: copy-paste values

| field | value |
|---|---|
| Project name | Knowledge-Gap Evals |
| One-line summary | 105 code-graded work tasks across coding, cloud systems and 2026-27 professional rules: four open-weight models score 63.5% closed-book, 98.4% when given the rule and 62.5% with an unrelated passage, so they fail for lack of knowledge, not reasoning. |
| Tracks | Coding, Systems, Open |
| GitHub repository | https://github.com/makrodis/hackathon (public; the eval is in `knowledge-gap-evals/`, and its README reruns everything with `./run_all.sh`) |
| Demo video | upload `knowledge-gap-evals/demo/demo.mp4` (106.7 s, 1080p) to YouTube unlisted or Drive and paste the link |
| Project site | optional: Lovable dashboard link if published |
| Models evaluated | moonshotai/Kimi-K3.1-Pro, zai-org/GLM-5.4, deepseek-ai/DeepSeek-V4.1-Flash-1017, thinkingmachines/inkling-2-small |
| Number of tasks | 105 |
| Grader | Exact match (code checks; no LLM judge) |
| Valkyrie org and run ID | n/a (local OpenAI-compatible runner on Modal Model APIs; Valkyrie export stub in `eval/export_valkyrie.py`) |

## Write-up (paste into the Markdown box)

## What we measure
Whether models fail real work tasks because they lack specific knowledge rather than reasoning ability. We wrote 105 short tasks in three suites: VersionShift (Coding: what a Python snippet does under a pinned 2024-26 runtime or library version), SLO-Knobs (Systems: documented cloud defaults and limits that decide latency, throughput and cost targets on AWS, Kubernetes, GCP and Modal) and RuleShift (Open: 2026-27 tax, Social Security, Medicare, state minimum wage and ICD-10-CM rules). Each task runs in three conditions: A closed-book, B with a ~100-word passage that states the rule but not the answer, and C with an unrelated passage of the same length. B−A is the size of the knowledge gap. C−A checks that extra context alone doesn't help. Each changed-rule task also stores the previous rule's answer, so we can tell stale knowledge from invented answers.

## Why existing evals miss it
The evals on the Coding, Systems and Open track pages (MaxxBench, ImpossibleBench, FrontierCode, Terminal-Bench, devops-bench, InfraBench, CloudOpsBench, ITBench, TaxCalcBench, legal and medical QA) grade outcomes in which knowledge, reasoning and tooling are mixed together. None of them isolates the knowledge part, tracks rules that changed after typical training cutoffs, or sorts errors into stale and invented. The A/B/C design does all three and shows which kinds of knowledge are missing.

## Tasks
105 new tasks (35 per suite) in JSONL, each a realistic work decision with one short answer: a letter, number, exact token or code. Every gold answer is tied to an official source: What's New pages, PEPs and NEPs, AWS, Kubernetes, GCP and Modal docs, IRS Rev. Procs, SSA and CMS notices, ICD-10-CM files and state labor departments. Every gold answer was re-derived by an independent verifier session that never saw the author's answer, and agreement was 35/35 per suite. Every coding snippet was also executed under the pinned version and the previous one. An automatic leak check rejects reference passages that contain the answer.

## Grader
Code only. Models must end with `ANSWER: <x>`. The grader normalizes the answer (markdown, Unicode, case, number formats) and then checks it by type: letter, number, exact alias or set. Unparseable answers count as wrong and are reported separately, as are calls cut off at the token limit. API errors are retried and excluded from scoring, and none remain. The grader has 37 unit tests. We hand-checked 20 random records: 18/20 matched at first, the 2 misses were bold-wrapped ANSWER lines, we fixed the parser and rescored all 3,780 stored responses, and then all 20 matched. Settings were the same for every model and condition (temperature 0.7, max_tokens 8192, reasoning_effort low), with 3 repeats and cluster-bootstrap 95% CIs over tasks.

## Results
Pooled over 4 models, closed-book / with the rule / unrelated passage:
- Coding: 77.9% / 98.6% / 74.0%, B−A +20.7 [11.0, 32.6]
- Systems: 66.4% / 99.8% / 66.2%, B−A +33.3 [20.7, 46.9]
- Open: 46.2% / 96.9% / 47.4%, B−A +50.7 [38.6, 63.6]

C−A is about 0 in every suite. On changed-rule tasks, closed-book accuracy is 31-33%, against 84-85% on unchanged rules. The biggest gaps are in cloud limits changed in 2024-26 (+84.7), new ICD-10-CM codes (+76.7) and 2027 Social Security and Medicare parameters (+70.8). The unchanged-rule control shows +5.6. In Coding and Systems, 60-66% of closed-book errors are exactly the previous version's answer. GLM-5.4 is clearly weakest closed-book, and the other three models are within each other's CIs. The full run was 3,780 calls and cost an estimated $4.51. Limitations, in brief: B is near the ceiling because the tasks are easy to reason about once the rule is known; 35 tasks per suite; open-weight models only; answers are fixed as of 2026-12-05.
