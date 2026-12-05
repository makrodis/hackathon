# IDEA — Systems track (sponsor: Modal)

## Chosen idea: **SLO-Knobs — "Will it hit the target?" platform-defaults & limits eval**

Production engineers decide whether a cloud service will meet its latency, throughput, reliability and
cost targets mostly from *documented platform facts*: autoscaler defaults (Kubernetes HPA tolerance and
scale-down stabilization window), hard quotas (Lambda burst-scaling rate, SQS visibility-timeout max,
DynamoDB per-partition throughput), timeout/retry semantics (API Gateway integration timeout, Pub/Sub
ack deadline, gRPC/Envoy retry defaults), and billing granularity (per-second vs per-ms vs min-charge,
idle/scale-to-zero windows on Modal / Cloud Run). Each task is a short text scenario with a concrete
target ("burst of 6,000 concurrent requests, how many seconds until Lambda can serve them all?", "will
this job exceed the max visibility timeout: yes/no", "which config value must change: A/B/C/D") whose
answer is a number, letter, or exact config key, code-gradable by exact/tolerance match. The reasoning
is trivial arithmetic once the platform fact is known; failure in closed-book (A) but success with the
cited doc excerpt (B) — and not with an unrelated passage (C) — isolates *missing operational knowledge*,
especially for facts that changed in 2023-2026 (e.g., Lambda's per-function 1,000-per-10s scaling,
API Gateway timeout increase, Modal `scaledown_window` rename). This directly serves the track's ask
("incorporate latency/throughput/reliability/cost targets", "long-tail of services", "cost little and
run quickly") and is cheap to run on Modal-hosted strong vs small open-weights models. Existing evals
(devops-bench, InfraBench, CloudOpsBench, ITBench, Terminal-Bench) test functional agentic ops on live
infra; none isolate whether the model *knows the numbers* that decide if a target is met.

## Knowledge categories (3-5, for per-category gap reporting)
1. **Autoscaling defaults & semantics** — K8s HPA (tolerance 0.1, 300 s scale-down stabilization,
   formula), KEDA, Cloud Run / Modal autoscaler knobs (concurrency, scaledown window, min containers).
2. **Hard quotas & service limits** — Lambda concurrency/burst scaling, SQS (visibility 12 h max,
   message 256 KiB, retention 14 d), DynamoDB partition limits, Cloud Run max concurrency/timeout.
3. **Timeout / retry / delivery semantics** — API Gateway integration timeout, Pub/Sub ack deadline
   range, SQS FIFO dedupe window (5 min), Envoy default retry/timeout, at-least-once behaviors.
4. **Billing & cost granularity** — per-ms/per-second billing, minimum charges, idle-billing rules
   (Lambda GB-s, Cloud Run instance vs request billing, Modal per-second GPU billing).
5. **Recent changes (2023-2026)** — facts whose values changed after common training cutoffs
   (tagged as a cross-cutting category to measure staleness).

## Example task sketches
1. *(Quotas / recent change)* "An AWS Lambda function with no reserved concurrency and ample account
   concurrency receives a sudden sustained burst needing 5,000 concurrent executions starting from 0.
   Under current Lambda scaling behavior, what is the minimum number of seconds until 5,000 concurrent
   executions are reachable? Answer with an integer." → 50 (1,000 per 10 s per function).
   Source: AWS Lambda Developer Guide, "Lambda scaling behavior"
   (docs.aws.amazon.com/lambda/latest/dg/scaling-behavior.html). Ref passage B gives the scaling-rate
   rule, not the number for 5,000.
2. *(Autoscaling defaults)* "A K8s HPA (autoscaling/v2, no `behavior` overrides) targets 50% CPU with
   10 replicas. Average CPU drops to 20% and stays there. (a) How many seconds after the drop is the
   earliest the HPA will scale down (ignore sync period)? (b) Desired replicas? Answer `a,b`."
   → `300,4`. Source: kubernetes.io docs "Horizontal Pod Autoscaling" (algorithm + default
   scale-down stabilization window).
3. *(Timeout / delivery semantics)* "A worker on Amazon SQS standard queue needs up to 14 hours to
   process one message and holds it invisible the whole time via ChangeMessageVisibility. Is this
   possible within a single receive? Answer YES or NO; if NO give the max hours as `NO,<h>`."
   → `NO,12`. Source: Amazon SQS Developer Guide, "Visibility timeout".

## Scoring table (1-5; Imp=importance, Nov=novelty, Thesis=thesis fit, Grad=objective gradability,
Feas=2h text feasibility w/ public sources, Track=fit with Systems/Modal criteria)

| # | Candidate | Imp | Nov | Thesis | Grad | Feas | Track | Total | Verdict |
|---|-----------|-----|-----|--------|------|------|-------|-------|---------|
| 1 | **SLO-Knobs: platform defaults/limits decide if a target is met** | 5 | 4 | 5 | 5 | 5 | 5 | **29** | **Chosen** |
| 2 | Modal-specific platform knowledge (decorators, `scaledown_window`, `max_containers`, GPU strings, `@modal.concurrent`, volumes commit semantics) | 4 | 5 | 5 | 5 | 4 | 5 | 28 | **Runner-up** (single-vendor; docs churn) |
| 3 | GPU serving capacity facts (vLLM defaults: `gpu_memory_utilization` 0.9, `max_num_seqs`, KV-cache size per token formula, H100/A100 HBM & bandwidth) → "does model X fit / max batch" | 5 | 4 | 4 | 4 | 4 | 5 | 26 | Kept as category idea; more arithmetic-heavy |
| 4 | Retry/backoff & idempotency semantics across SDKs (AWS SDK standard retry mode max attempts 3, gRPC retry policy, Stripe idempotency key TTL) | 4 | 4 | 5 | 5 | 4 | 4 | 26 | Folded into #1 category 3 |
| 5 | Cloud billing-granularity cost calculator (per-ms/per-s/min-charge rules) | 4 | 3 | 4 | 5 | 4 | 4 | 24 | Folded into #1 category 4; prices change too fast to stand alone |
| 6 | Kafka/queue config defaults (acks=all default since 3.0, `max.poll.interval.ms` 300000, rebalance) → restart/redelivery outcomes | 4 | 4 | 5 | 5 | 4 | 4 | 26 | Strong; could be a #1 category if time permits |
| 7 | Linux/kernel networking tunables affecting latency (somaxconn default 4096 since 5.4, TIME_WAIT 60 s, Nagle) | 3 | 4 | 4 | 5 | 4 | 3 | 23 | Narrower; less "service target" |
| 8 | Agentic flash-traffic / region-drain benchmark on live Modal infra (track's own examples) | 5 | 3 | 2 | 4 | 1 | 5 | 20 | Rejected: needs live infra/agents, not a knowledge gap, not 2h |
| 9 | SRE incident root-cause MCQ from log snippets | 4 | 2 | 2 | 3 | 3 | 3 | 17 | Rejected: mainly reasoning; overlaps ITBench/InfraBench |
| 10 | Write a Dockerfile/K8s manifest that passes tests | 3 | 1 | 2 | 4 | 2 | 3 | 15 | Rejected: functional coding, covered by Terminal-Bench/devops-bench |

## Rationale (3 sentences)
Whether a service hits its latency/throughput/reliability/cost target usually hinges on a handful of
long-tail, frequently changing platform numbers that models half-remember, so this is exactly the
"enough intelligence, not enough knowledge" gap the hackathon targets and the "targets" dimension the
Systems track says existing functional evals miss. Every answer is a single number/letter/token tied to
an official vendor doc or kubernetes.io page, so grading is exact-match code and the A/B/C design cleanly
attributes gains to the supplied fact rather than extra context. It is text-only, cheap and fast to run
on Modal-hosted large vs small models, and 20-40 tasks can be written in ~2 hours from ~8-10 doc pages.

## Runner-up
**Modal Platform Knowledge eval** — same A/B/C design but every task grounded in modal.com/docs
(autoscaling params, concurrency, GPU selection, volumes, cold-start/memory snapshots, billing);
maximal sponsor fit, but single-vendor and sensitive to docs churn.
