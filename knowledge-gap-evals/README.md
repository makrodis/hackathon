# Knowledge-Gap Evals: models can reason, they just don't know

**Four open-weight models score 63.5% on 105 short work tasks closed-book, 98.4% when given a ~100-word passage stating the rule, and 62.5% when given an unrelated passage of the same length.** On tasks whose rule changed in 2024-2026, closed-book accuracy falls to about 31-33%, compared with 84-85% on rules that did not change. The tasks span three domains: Python version semantics (Coding), cloud platform limits (Systems), and 2026-27 tax, payroll, Medicare and medical-coding rules (Open). Each task is graded by code against an official source, and each failure category names a specific body of knowledge that model builders could add.

![Pooled results](results/headline_chart.png)

| suite (track) | tasks | A closed-book | B rule given | C unrelated passage | B−A (95% CI) | C−A (95% CI) | random baseline |
|---|---|---|---|---|---|---|---|
| VersionShift (Coding) | 35 | 77.9% | 98.6% | 74.0% | **+20.7** [11.0, 32.6] | −3.8 [−8.6, 0.5] | 18.4% |
| SLO-Knobs (Systems) | 35 | 66.4% | 99.8% | 66.2% | **+33.3** [20.7, 46.9] | −0.2 [−2.9, 2.4] | 14.9% |
| RuleShift (Open) | 35 | 46.2% | 96.9% | 47.4% | **+50.7** [38.6, 63.6] | +1.2 [−1.9, 5.0] | 5.7% |

Each row is pooled over 4 models × 3 repeats. CIs are cluster-bootstrap intervals over tasks (2,000 resamples). Every number in this README comes from `results/headline.json` and `results/<suite>/summary.md`, produced by the run on 2026-12-05.

## Rerun everything with one command

```sh
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt   # or pip install -r requirements.txt
./run_all.sh --dry-run          # mock model, no keys, writes only results/dryrun/
cp .env.example .env            # add Modal proxy token + Model API URLs
./run_all.sh                    # validate -> run (4 models x A/B/C x 3 repeats) -> rescore -> analyze
```

Runs resume: each call is appended to `results/<suite>/raw.jsonl` as soon as it returns, and calls already on disk are skipped on restart. `--retry-errors` re-runs rate-limited or timed-out calls, and `--pilot` runs 10 tasks per suite with 1 repeat. The full run is 3,780 calls and cost an estimated **$4.51** in Modal Model API tokens (`results/<suite>/spend.jsonl`).

## What we measure

The hackathon thesis is that models have enough intelligence but not enough knowledge for some specific tasks. We test that directly. Every task is a short, realistic work decision that is easy to work out once you know one specific fact or rule. Some examples:
- what this snippet prints under pandas 3.1;
- how long Lambda takes to scale from 2,000 to 6,500 concurrent executions;
- how much excess Social Security tax a two-job employee gets back for 2027.

Each task runs in three conditions with the same prompt template:

- **A, closed-book:** the task alone.
- **B, knowledge provided:** the task plus a short "Reference notes" passage (85-139 words) that states the rule but not the answer. The model still has to apply it: compute through brackets, map a rule onto a snippet, or build a code.
- **C, control:** the task plus an unrelated technical passage of similar length, under the same "Reference notes" label.

If B is much higher than A and C stays close to A, the model had the reasoning and lacked the knowledge. The extra context did not help by being extra context. This held in every suite and for every model: no C−A interval excludes zero in the positive direction, and every B−A interval excludes zero.

Every task with a changed rule also stores a **`stale_answer`**: what the same calculation gives under the previous rule or version. This lets us tell apart outdated knowledge (the model correctly applied last year's rule) from missing knowledge (the answer matches neither the current nor the old rule).

## Why existing evals miss it

- **Coding:** MaxxBench, ImpossibleBench, FrontierCode and Terminal-Bench measure agent behaviour and code generation. In those, a failure mixes reasoning, tooling and knowledge. Version-aware code benchmarks such as VersiCode and GitChameleon cover library histories up to 2023-24 and grade generated code. VersionShift targets 2024-26 breaking changes, including releases after typical training cutoffs (CPython 3.15, pandas 3.1, NumPy 2.5, SQLAlchemy 2.1), and keeps the reasoning trivial.
- **Systems:** devops-bench, InfraBench, CloudOpsBench, ITBench and Terminal-Bench check whether infrastructure ends up working. None of them checks whether the model knows the documented numbers that decide whether a design meets its latency, throughput or cost target. In real use, that gap shows up later as an outage or a surprise bill.
- **Open:** TaxCalcBench computes whole returns for a fixed tax year. Legal and medical QA sets mostly test stable knowledge. None of them tests whether a model has this year's parameters, or sorts its wrong answers into stale and invented.

## Tasks

105 new tasks, 35 per suite, written for this eval and not taken from any existing benchmark. The schema and authoring rules are in [`docs/TASK_FORMAT.md`](docs/TASK_FORMAT.md). Tasks are in `suites/<suite>/tasks.jsonl` and sources are listed in `suites/<suite>/SOURCES.md`.

| suite | categories (n) | answer types | ground truth |
|---|---|---|---|
| [VersionShift](suites/coding/README_SECTION.md) | runtime_semantics 9, dataframe_defaults 8, framework_migration 7, deprecation_removal 6, numeric_array_semantics 5 | 18 choice, 13 exact, 4 number | Every snippet was **executed** under the pinned version and again under the previous one (`suites/coding/tools/build_tasks.py --run`), and each task cites the official What's New page, NEP or migration guide. |
| [SLO-Knobs](suites/systems/README_SECTION.md) | quotas_limits 9, timeouts_retries 9, autoscaling 7, recent_changes 6, billing_cost 4 | 22 number, 13 choice | The official AWS, Kubernetes, Google Cloud or Modal doc page was opened on 2026-12-05, and the read date is recorded per task. 10 tasks use Modal docs. |
| [RuleShift](suites/open/README_SECTION.md) | federal_tax 9, stable_control 9, social_insurance 8, medical_coding 5, state_labor 4 | 28 number, 7 exact | IRS Rev. Procs, the SSA notice in the Federal Register, CMS, the CMS ICD-10-CM files, and state labor departments. 9 unchanged-rule controls are included. |

**Quality controls:**
- **Independent check:** every gold answer was re-derived by a separate verifier session that saw only the question, the choices and the source URL, never the author's answer. Agreement was 35/35 per suite, after the fixes listed in each suite's `verification.jsonl`.
- **Leak check:** `eval/validate.py` fails a task if its gold answer, or the text of its correct option, appears verbatim in the reference passage. It also flags B/C passages whose lengths differ by more than 1.5×.
- **Cuts:** tasks that were ambiguous, widely known or guessable were cut during authoring. The reasons are in each suite's README_SECTION.

## Grader

The grader is code only; no model grades anything. Models must end with `ANSWER: <x>`. `eval/score.py` takes the last ANSWER line, strips markdown, applies Unicode NFC and casefolding, and then compares by answer type:
- choice: letter match;
- number: number match, with commas, `$` and `%` handled;
- exact: alias match;
- set: order-free set match.

Unparseable answers count as wrong and are reported in their own column. Calls cut off at the token limit are also reported, and the model's hidden reasoning is never searched for an answer. API errors and timeouts are retried with backoff, and calls that still fail are excluded from scoring and reported separately (0 remain in the final data). The grader has 37 unit tests: `python -m unittest`.

**Hand check of the grader:** we hand-graded 20 random records, 10 the grader marked correct and 10 it marked wrong, against the raw responses.
- 18 of 20 matched.
- The 2 mismatches were bold-wrapped lines such as `**ANSWER: [inf]**`, which the parser missed.
- We fixed the parser, added tests, and rescored all 3,780 stored responses without new API calls (`eval/rescore.py`). This changed 5 records' correctness.
- After the fix, all 20 match.

**Fixed settings for every model and condition:** temperature 0.7, top_p 1.0, max_tokens 8192, `reasoning_effort=low`, timeout 300 s, 3 repeats, and one system prompt and template (`eval/prompts.py`, `config/settings.json`). The pilot ran with max_tokens 4096, and DeepSeek ran out of tokens on half its closed-book RuleShift calls, so we raised the limit for all models before the full run. The pilot is kept in `results/pilot_v1/`.

**Models.** The model strings were recorded from the API response, all served as Modal Model APIs:

| alias | model | closed-book (A), mean of 3 suites |
|---|---|---|
| kimi-k3.1-pro | `moonshotai/Kimi-K3.1-Pro` | 67.6% |
| inkling-2-small | `thinkingmachines/inkling-2-small` | 68.6% |
| deepseek-v4.1-flash | `deepseek-ai/DeepSeek-V4.1-Flash-1017` | 67.3% |
| glm-5.4 | `zai-org/GLM-5.4` | 50.5% |

## Results

The full tables are in [`results/summary.md`](results/summary.md), including per model, outcome breakdowns, per category, stale rates and repeat agreement. The per-suite chart is `results/main_chart.png`.

![Per-suite, per-model results](results/main_chart.png)

**1. The gap is knowledge, and it is largest where knowledge changed.** Splitting tasks by whether the underlying rule changed:

| suite | changed-rule tasks: A → B | unchanged-rule tasks: A → B |
|---|---|---|
| SLO-Knobs | 32.6% → 100.0% | 84.1% → 99.6% |
| RuleShift | 30.7% → 97.7% | 85.0% → 95.0% |

(All 35 VersionShift tasks are changed-behaviour tasks: 77.9% → 98.6%.)

**2. Which kinds of knowledge produce the biggest gaps** (B−A, pooled over models):

| knowledge type | suite | B−A |
|---|---|---|
| Platform limits changed 2024-26 (SQS 1 MiB, Lambda 1,800 s, Kinesis 10 MiB…) | systems / recent_changes | +84.7 |
| New ICD-10-CM codes (FY2026-27) | open / medical_coding | +76.7 |
| 2027 Social Security and Medicare parameters | open / social_insurance | +70.8 |
| 2027 state minimum wages | open / state_labor | +64.6 |
| 2026-27 federal tax parameters (OBBBA, Rev. Proc. 2026-35) | open / federal_tax | +57.4 |
| Cloud billing rules | systems / billing_cost | +37.5 |
| pandas 3.0/3.1 defaults | coding / dataframe_defaults | +34.4 |
| ... | | |
| NumPy 2 promotion rules (NEP 50, NEP 51) | coding / numeric_array_semantics | +6.7 |
| **Unchanged professional rules (control)** | open / stable_control | **+5.6** |

The unchanged-rule control has almost no gap, which is what we would expect if the passages help by supplying missing knowledge rather than by making the task easier to reason about.

**3. Many errors are outdated rather than invented.** Of the closed-book wrong answers, the share that exactly matches the previous rule's answer is:
- VersionShift: 56 of 93 (60%);
- SLO-Knobs: 93 of 141 (66%);
- RuleShift: 59 of 226 (26%). The rest of RuleShift's errors are mostly plausible numbers that match neither rule.

**4. Model separation.** GLM-5.4 is clearly weakest closed-book in every suite: 26.7% on RuleShift against 55-57% for the best models, and 51.4% on SLO-Knobs against 69-72%. It also gains the most from the passage. The other three are within each other's CIs, so with 35 tasks per suite we do not claim an order among them. Inkling 2 Small, a small model, matches Kimi K3.1 Pro here, which is itself evidence that these tasks reward knowledge rather than scale of reasoning.

**5. Stability:** per-model agreement across the 3 repeats is 76-96% (`repeat agreement` column).

### Error analysis: five failure categories

Every example below is from the full run, `results/<suite>/failure_examples.md`.

1. **Stale default.** The model applies the documented value from before the change. *systems-006:* asked for a Cloud Run service's maximum concurrent requests with 4 vCPUs, 5 instances and the default concurrency, three of four models answered `400` (80 per instance). The current default is 80 per vCPU, so the answer is `1600`. With the passage, all four answered 1600.
2. **Previous-version semantics.** The code trace is right but the library version is wrong. *coding-021:* `read_csv(..., dtype="category")` on ZIP codes under pandas 3.1. Kimi K3.1 Pro answered `['02134', '10001']`, the pandas ≤3.0 result; pandas 3.1 infers numeric categories, `[2134, 10001]`.
3. **Unaware of a new identifier.** *open-024:* relapsing-remitting multiple sclerosis in a February 2026 visit. Kimi K3.1 Pro and DeepSeek answered `G35`, the code before the FY2026 split; the correct code is `G35.A`. In *coding-006*, GLM-5.4 (control condition) said lazy imports are "a proposal, not implemented in CPython 3.15". PEP 810 shipped in 3.15.
4. **Plausible invented figure.** *open-004:* excess Social Security tax for an employee with two 2027 jobs. DeepSeek answered `$1,661.60`, which implies a wage base of $193,200. That matches neither the 2027 base ($1,717.40 is the right answer) nor the 2026 base ($2,201.00 would be the stale answer). The arithmetic was right and the parameter was made up.
5. **Outdated mechanism.** *systems-008:* time for Lambda to scale from 2,000 to 6,500 concurrent executions. GLM-5.4 used the old account-level "burst then 1,000 per second" model and answered `5` seconds. Under the current model, scaling is per function, 1,000 every 10 seconds, so the answer is `45`.

**A related symptom:** when DeepSeek can't recall a figure, it often keeps reasoning until it hits the token limit. In closed-book RuleShift, 13 of 105 calls were cut off at 8,192 tokens, against 0 of 105 with the passage (outcome table in `results/open/summary.md`).

### What model builders should add

- Release notes and What's New pages for major libraries and runtimes, kept current and tied to version numbers.
- Official limits, quotas and defaults pages from cloud providers, with change dates.
- Annual government parameter releases (IRS Rev. Procs, SSA and CMS notices, state wage orders) and code-set updates (ICD-10-CM addenda), tied to the year they apply to.
- Training data that ties each value to a date or version, so models can say which year's rule they are applying instead of mixing years.

## How this addresses the judging criteria

1. **Better than what exists:** existing evals in all three tracks grade outcomes in which knowledge and reasoning are mixed together. The A/B/C design separates the two and measures how big the knowledge part is, per type of knowledge. `stale_answer` further separates outdated knowledge from invented answers. No eval listed on the track pages does either.
2. **Expert-quality tasks:** each task is a real work decision, such as upgrade review, capacity planning, payroll, tax projection or medical coding. Each has one answer backed by an official source; coding answers were also confirmed by execution, and every task was independently re-derived. Wrong answers here mean wrong paychecks, claim denials, outages or broken upgrades.
3. **A grader you can trust:** exact code checks only, 37 unit tests, a hand check of 20 records (20/20 after one fix), and unparseable, truncated and error counts reported separately.
4. **Results that separate models:** closed-book scores range from 26.7% to 83.8% across model-suite cells, no model is above 90% closed-book, and GLM-5.4 separates clearly. More importantly, the conditions separate: B−A runs from +16 to +66 points and C−A is about 0.
5. **Built the way good evals are:** JSONL tasks with a documented schema, fixed settings, one command to rerun, resumable runs that log spend, a dry-run mode, raw responses committed, and a Valkyrie export stub (`eval/export_valkyrie.py`).

## Limitations

- **B is near the ceiling (96.9-99.8%).** The passages give the rule but not the answer, and the leak check enforces that. Still, applying the rule is usually one lookup or one calculation. B−A therefore measures missing knowledge on tasks that are easy to reason about once you know the rule. It does not show these models would succeed on long, multi-step versions of the same work.
- **35 tasks per suite.** Per-model CIs are about ±13 points, so differences among the top three models are not significant.
- **Open-weight models only,** served through Modal at `reasoning_effort=low`. We had no API access to closed frontier models. Higher reasoning effort might recall more (or loop more).
- **Snapshot date 2026-12-05.** Answers are "in force or officially announced" on that date and will go stale. Every task records its source and read date so it can be refreshed.
- **One verifier family.** Task authoring and independent verification were done by Claude-based agents with source checks, plus execution for coding. No domain expert (CPA, certified coder, SRE) reviewed the tasks.
- **Some sources needed workarounds.** ssa.gov blocks scripted fetches, so SSA figures cite the Federal Register copy of the notice. For two RuleShift tasks, one figure comes from a second official page, as noted in `notes`.
- **Correlated items.** A few tasks share an underlying change; for example, three coding tasks depend on NEP 50. Per-category gaps with n=4-5 tasks are indicative only.
- **Stale share undercounts outdated knowledge.** It only counts exact matches to the immediately previous rule, so a model applying a rule from two years earlier is counted as "other wrong".

## Repository layout

```
run_all.sh                  one command: validate -> run -> rescore -> analyze
eval/                       prompts, client (Modal OpenAI-compatible + mock), run, score, rescore, analyze, examples, validate
config/                     models.json (4 Modal Model APIs), settings.json (fixed decoding settings)
suites/{coding,systems,open}/  tasks.jsonl, control_pool.jsonl, verification.jsonl, SOURCES.md, README_SECTION.md, IDEA.md
results/                    headline.json, summary.md, charts; results/<suite>/raw.jsonl (every response), spend.jsonl, failure_examples.md
docs/TASK_FORMAT.md         task schema and authoring rules
ideas/                      the Step-0 idea research for all 8 tracks
STATUS.md, BLOCKERS.md, DESIGN_DECISIONS.md
```
