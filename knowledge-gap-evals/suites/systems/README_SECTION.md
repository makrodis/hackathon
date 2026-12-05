# Systems track: SLO-Knobs ("Will it hit the target?")

## What it measures

Engineers judge whether a service will meet its latency, throughput, reliability and cost targets
mostly from documented platform numbers: autoscaler defaults, hard quotas, timeout and retry
semantics, and billing rules. SLO-Knobs asks whether a model knows those numbers well enough to make
the decision. Each of the 35 tasks is a short work scenario, such as "will this job outlive the queue's
visibility limit", "how many shards", "how many records get flushed before the instance is killed" or
"what will Billed Duration be". The answer is a number or a letter. Once the platform fact is known the
arithmetic is trivial, so if a model fails closed-book (A), succeeds with the cited fact (B) and does not
improve with an unrelated passage (C), it is missing operational knowledge, not reasoning ability.

Platforms covered: AWS (Lambda, SQS, Kinesis, DynamoDB, API Gateway), Kubernetes (HPA, Deployments,
node lifecycle), Google Cloud (Cloud Run, Pub/Sub) and Modal, the track sponsor (10 tasks: autoscaling
window, per-Function container cap, GPU counts, Queue limits, web-endpoint 150 s / 303 behavior,
per-attempt timeouts, `modal.Retries` backoff defaults, default timeout, and CPU and disk billing rules).

## Why existing evals in this track miss it

The evals this track lists (devops-bench, InfraBench, CloudOpsBench, ITBench, Terminal-Bench) test
functional, agentic operations: a task passes if the commands or manifests work on live or simulated
infrastructure. None of them checks whether the model knows the numbers that decide whether a design
meets a target, such as a 12-hour visibility ceiling counted from first receive, a per-mapping 1,250
concurrency cap, or a 10-second SIGTERM grace period. In an agentic run that gap shows up later as an
outage or a surprise bill, not as a failed test. Those evals also cannot tell missing knowledge from
weak reasoning. SLO-Knobs isolates it with the A/B/C design and code-graded short answers, and it costs
little to run (35 short prompts × 3 conditions).

## Knowledge categories

| category | n | what it covers |
|---|---|---|
| autoscaling | 7 | HPA tolerance, default scale-up/scale-down policies and stabilization, Deployment surge/unavailable rounding, Modal scaledown window and per-Function container cap, Cloud Run concurrency default |
| quotas_limits | 9 | Lambda scaling rate, Kinesis shard limits, DynamoDB per-partition WCU, SQS event source mapping cap, API Gateway vs Lambda payload, Modal GPU counts and Queue limits, Pub/Sub retention, Lambda memory/vCPU |
| timeouts_retries | 9 | SQS visibility ceiling, FIFO dedup window, API Gateway integration timeouts, Modal 150 s web limit, Modal per-attempt timeout and Retries backoff, Modal default timeout, Pub/Sub push ack deadline, Cloud Run SIGTERM grace |
| billing_cost | 4 | Lambda INIT-phase billing (Aug 2025), Modal disk-to-memory billing ratio, Modal request-vs-usage CPU billing, Cloud Run request-based vs instance-based billing |
| recent_changes | 6 | Values that changed in 2024-2026, each with a recorded `stale_answer`: SQS max message 1 MiB, Lambda max timeout 1,800 s, Lambda+SQS visibility (6 × 1,800 s), K8s node-monitor-grace-period 50 s, Kinesis 10 MiB records, Lambda async payload 1 MB |

12 tasks have a `stale_answer` (the pre-change or commonly memorised value), so the analysis can
report "stale" as a separate failure mode from "wrong". Of these, 6 are in recent_changes; the others
are systems-006, 011, 017, 019, 026 and 027.

## Example task per category

- **autoscaling** (systems-002): an HPA with no `behavior` section is at 3 replicas and the
  recommendation jumps to 40. What is the largest count in the first scale-up step? Gold **7**, from
  the default policies (+100% or +4 pods per 15 s, selectPolicy Max). The common error is 6.
- **quotas_limits** (systems-011): two SQS event source mappings feed one Lambda function, with
  account concurrency at 5,000. What is the maximum concurrent invocations they can drive? Gold
  **2500** (1,250 per mapping). Stale: 2000.
- **timeouts_retries** (systems-021): Modal `timeout=600, retries=Retries(max_retries=2)` and every
  attempt hangs. How many seconds pass before `FunctionTimeoutError`? Gold **1800**, because the timeout
  is per attempt.
- **billing_cost** (systems-027): a ZIP/managed-runtime Lambda cold start with Duration 412.30 ms and
  Init 287.55 ms. What is the Billed Duration? Gold **700**, since INIT has been billed since Aug 2025.
  Stale: 413.
- **recent_changes** (systems-034): a K8s node stops heartbeating at t=0, with defaults throughout.
  When are its pods evicted? Gold **350** (50 s grace period since v1.32, plus a 300 s automatic
  toleration). Stale: 340.

## How answers were sourced and verified

- Every gold was derived from an official page (docs.aws.amazon.com, an AWS Compute Blog
  announcement, kubernetes.io, cloud.google.com, modal.com/docs) that the author opened on 2026-12-05.
  The webfetch tool returned HTTP 403 for AWS docs, so those pages were fetched with curl and rendered
  to text. `SOURCES.md` lists the URL and the place on the page for each task. The author did not rely
  on memory for any gold; "stale" values that come from recollection are marked as such in `notes`.
- Reference passages (80-130 words) paraphrase the rule and cite the page, but never contain the final
  answer. `python -m eval.validate --suite systems` passes the leak check and the B/C length check with
  0 errors and 0 warnings. One choice task whose passage restated the correct option was rewritten as
  a number task (systems-026).
- **Independent verification:** fresh `claude -p` sessions received only the question, the choices
  and the source URL(s), with no gold and no passage. They had to open the pages and re-derive each
  answer. Result: **36/36 agreement**, including a re-run on the 13 choice tasks after their options
  were re-ordered. Raw verifier output is in `verification_raw/` and per-task records are in
  `verification.jsonl`.
- Quality pass: choice options were balanced in length and gold letters spread across A-D, so the
  longest option is no longer a cue. Wording such as "under current limits", which hints that a value
  changed, was removed. Edge-ambiguous timings were fixed (the FIFO re-send at 11 min became 13 min,
  away from the 5-minute window boundary). The ambiguous Lambda burst example in IDEA.md (0 → 5,000
  gives 40 s or 50 s) was replaced by systems-008, which starts from a steady state and states the
  continuous-refill assumption.

## Design decisions (suite-local log)

- Five categories: four by knowledge type plus a cross-cutting `recent_changes` bucket, so staleness
  is reported as its own gap. Trade-off: a recent-change item is counted only in recent_changes and
  not in its topical category. (Decided by the suite builder.)
- Mostly number answers (22 of 35) to cut the 25% guess floor. The remaining 13 are choice tasks where
  the decision ("send directly vs. Extended Client") is the realistic output.
- Modal is weighted heavily (10 of 35) for the sponsor, using only behavior that Modal documents with a
  specific value.
- Dropped systems-025 (Lambda async default of 2 retries). It is widely known and likely near ceiling
  closed-book. Its verification record is kept and marked as dropped.
- `tasks.jsonl` is generated from `build_tasks.py`, which sets `verified` from `verification.jsonl`.
  `SOURCES.md` is generated by `make_sources.py`.

## Known limitations

- Docs change: golds reflect pages as read on 2026-12-05. Several values (Lambda 30-min timeout, async
  1 MB, Kinesis 10 MiB, SQS 1 MiB) changed recently, and some may change again.
- A few tasks need stated idealizations (continuous Lambda refill, exact HPA timing, Modal containers
  idling for the full scaledown window). The questions spell these out, but real systems are noisier.
- The exact dates for some stale values come from the author's recollection, not a fetched changelog
  (noted per task). The current value is always page-verified.
- The verifier was a single model family (Claude) with web access. Agreement shows the gold can be
  derived from the cited page, not that every expert would phrase the scenario the same way.
- Small n per category (4-9), so per-category gaps have wide confidence intervals.
- systems-016 (Lambda 1,769 MB per vCPU) assumes the documented linear memory-to-CPU proportion holds
  at 2 vCPUs.
