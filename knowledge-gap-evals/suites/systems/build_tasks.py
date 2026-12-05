"""Source of truth for suites/systems/tasks.jsonl (SLO-Knobs).

Run: python3 suites/systems/build_tasks.py
Writes tasks.jsonl next to this file. `verified` is set from verification.jsonl
(true only when the independent verifier agreed with the gold).
All sources read on 2026-12-05 (see notes per task).
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
READ = "Source page read 2026-12-05."

T = []


def task(**kw):
    kw.setdefault("notes", "")
    kw["notes"] = (kw["notes"] + " " + READ).strip()
    T.append(kw)


# --------------------------------------------------------------------------
# Category: autoscaling (defaults & semantics of autoscalers)
# --------------------------------------------------------------------------
task(
    id="systems-001", category="autoscaling",
    question=(
        "A Kubernetes HorizontalPodAutoscaler (autoscaling/v2) scales a Deployment on average CPU "
        "utilization with a target of 60%. It has no `behavior` section and no per-HPA tolerance set, "
        "and the kube-controller-manager runs with default flags. The Deployment currently has 12 "
        "ready replicas, all with fresh metrics, and average CPU utilization is steady at 65%. "
        "Ignoring stabilization windows, how many replicas will the HPA set as desired on its next "
        "sync? Answer with an integer."),
    answer_type="number", gold=12,
    reference_passage=(
        "Kubernetes HPA algorithm (kubernetes.io, Horizontal Pod Autoscaling): the controller computes "
        "desiredReplicas = ceil(currentReplicas x currentMetricValue / desiredMetricValue), where the "
        "current value for a utilization target is the average across the target's pods. Before acting, "
        "the controller compares the usage ratio (current / desired) with 1.0: if the ratio is close "
        "enough to 1.0 that it falls inside the tolerance band, the controller skips scaling entirely "
        "and keeps the current replica count. The default cluster-wide tolerance is 0.1, i.e. ten "
        "percent either side of the target, and it is set by the kube-controller-manager flag "
        "--horizontal-pod-autoscaler-tolerance. Since the configurable-tolerance feature, an HPA can "
        "override it per direction with behavior.scaleUp.tolerance or behavior.scaleDown.tolerance; "
        "when those fields are absent the cluster default applies."),
    source_url="https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/",
    source_title="Kubernetes docs: Horizontal Pod Autoscaling",
    source_excerpt_summary="'Algorithm details' (tolerance 0.1 by default) and 'Tolerance' section (default cluster-wide tolerance of 10%).",
    notes="Ratio 65/60 = 1.083 < 1.1, so no scaling. Naive formula without tolerance gives ceil(13.0)=13 (stale/common error).",
)

task(
    id="systems-002", category="autoscaling",
    question=(
        "A Kubernetes HPA (autoscaling/v2) has no `behavior` section, so all default scaling "
        "behavior applies. Its Deployment has 3 replicas and a sudden traffic spike makes the metric-"
        "based recommendation jump to 40 replicas (maxReplicas is 50). What is the largest replica "
        "count the HPA can set in its first scale-up step (i.e. within the first scale-up policy "
        "period)? Answer with an integer."),
    answer_type="number", gold=7,
    reference_passage=(
        "Kubernetes HPA default behavior (kubernetes.io, Horizontal Pod Autoscaling, 'Default "
        "behavior'): values you do not set in `behavior` are merged with defaults. For scale-up there "
        "is no stabilization window, so the target scales up immediately, but the rate is limited by "
        "two default policies evaluated over a 15-second period: one allows adding 100% of the "
        "currently running replicas, the other allows adding a fixed 4 pods. selectPolicy defaults to "
        "Max, meaning the policy that permits the larger change wins. For scale-down the default "
        "stabilization window is 300 seconds and a single policy allows removing 100% of current "
        "replicas per 15 seconds. The limits apply per period, so reaching a far-away recommendation "
        "takes several periods."),
    source_url="https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/",
    source_title="Kubernetes docs: Horizontal Pod Autoscaling",
    source_excerpt_summary="'Default behavior' YAML and paragraph: scaleUp policies Percent 100 / Pods 4 per 15s, selectPolicy Max.",
    notes="3 + max(3, 4) = 7. Common wrong answers: 6 (only the 100% policy) or 40 (no rate limit).",
)

task(
    id="systems-003", category="autoscaling",
    question=(
        "A Kubernetes HPA (autoscaling/v2) runs a Deployment at 10 replicas. Its `behavior` section "
        "only sets `scaleDown.policies: [{type: Pods, value: 1, periodSeconds: 60}]`; nothing else "
        "(no stabilizationWindowSeconds) is set. At t=0 load drops and from then on every "
        "recommendation is 4 replicas. Assume metrics and syncs are instantaneous, the first "
        "reduction happens exactly when the stabilization window allows it, and each later reduction "
        "happens exactly when the policy allows it. At what time t (seconds) does the Deployment first "
        "reach 4 replicas? Answer with an integer."),
    answer_type="number", gold=600,
    reference_passage=(
        "Kubernetes HPA scaling behavior (kubernetes.io, Horizontal Pod Autoscaling): the `behavior` "
        "field is merged with defaults, so only the fields you specify replace default values. For "
        "scale-down, the default stabilization window is 300 seconds: the controller looks at all "
        "recommendations made during the window and uses the highest one, so a lower replica count "
        "only takes effect once it has been recommended for the whole window. Scaling policies then "
        "cap the rate of change: a Pods policy with value N and periodSeconds P allows at most N pods "
        "to be removed in any P-second period. The default scale-down policy (100% per 15 s) is "
        "replaced when you supply your own scaleDown.policies list, but the stabilization window stays "
        "at its default unless stabilizationWindowSeconds is set."),
    source_url="https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/",
    source_title="Kubernetes docs: Horizontal Pod Autoscaling",
    source_excerpt_summary="'Stabilization window', 'Scaling policies' and 'Default behavior' sections.",
    notes="Stabilization 300 s, then 6 removals one per 60 s: 10->9 at 300, ... ->4 at 300+5*60=600. Assumptions stated in the question to remove edge ambiguity.",
)

task(
    id="systems-004", category="autoscaling",
    question=(
        "A Kubernetes Deployment with `replicas: 6` uses the default RollingUpdate strategy (no "
        "maxSurge / maxUnavailable specified). During a rollout, what is the minimum number of pods "
        "that the Deployment controller guarantees stay available? Answer with an integer."),
    answer_type="number", gold=5,
    reference_passage=(
        "Kubernetes Deployment rolling updates (kubernetes.io, Deployments): "
        ".spec.strategy.rollingUpdate.maxUnavailable is the maximum number of pods that can be "
        "unavailable during an update and .spec.strategy.rollingUpdate.maxSurge is the maximum number "
        "of pods created above the desired count. Both accept an absolute number or a percentage of "
        "desired pods and both default to 25%. When a percentage is given, the absolute number for "
        "maxUnavailable is calculated by rounding down, while the absolute number for maxSurge is "
        "calculated by rounding up. The controller keeps at least (desired - maxUnavailable) pods "
        "available and at most (desired + maxSurge) pods in total during the rollout."),
    source_url="https://kubernetes.io/docs/concepts/workloads/controllers/deployment/",
    source_title="Kubernetes docs: Deployments",
    source_excerpt_summary="'Max Unavailable' (default 25%, rounding down) and 'Max Surge' (default 25%, rounding up) sections.",
    notes="25% of 6 = 1.5 -> maxUnavailable rounds down to 1 -> 5 available. Rounding up would give 4.",
)

task(
    id="systems-005", category="autoscaling",
    question=(
        "A Modal Function is deployed with default autoscaling settings (no min_containers, "
        "buffer_containers or scaledown_window set) and receives requests one at a time. Each request "
        "takes 1 second. Requests arrive at t = 0, 40, 130, 175 and 300 seconds. Assume exactly one "
        "container serves all requests when warm, and that an idle container shuts down once it has "
        "been idle for a full scaledown window (and not earlier). How many cold starts (new "
        "containers) occur in total, counting the first one at t=0? Answer with an integer."),
    answer_type="number", gold=3,
    reference_passage=(
        "Modal autoscaling (modal.com docs, Scaling out / Cold start performance): every Function is "
        "an autoscaling pool of containers that scales to zero by default when there are no inputs. "
        "Containers stay running for a short period after demand drops because the autoscaler "
        "considers recent demand; the scaledown_window parameter on the function decorator sets how "
        "many seconds of recent demand are considered. If you do not set it, the window is one minute, "
        "and it may be configured anywhere from two seconds up to one hour. A longer window reduces "
        "cold starts for infrequent traffic but you are billed for idle resources while the container "
        "waits. min_containers keeps a warm floor and buffer_containers keeps extra idle containers "
        "while the Function is active."),
    source_url="https://modal.com/docs/guide/cold-start",
    source_title="Modal docs: Cold start performance",
    source_excerpt_summary="'Keep containers warm for longer with scaledown_window': defaults to 60 seconds, settable between two seconds and sixty minutes.",
    notes="Idle gaps: 39 s (warm), 89 s (cold), 44 s (warm), 124 s (cold) -> 3 cold starts. With a 300 s or 20 min belief the answer would be 1.",
)

task(
    id="systems-006", category="autoscaling",
    question=(
        "A Google Cloud Run service is created for the first time with `gcloud run deploy`, with "
        "--cpu=4 and --max-instances=5, and the concurrency flag is not set. Under Cloud Run's "
        "documented default, what is the maximum number of requests the service can process "
        "simultaneously across all instances? Answer with an integer."),
    answer_type="number", gold=1600, stale_answer=400,
    reference_passage=(
        "Cloud Run maximum concurrent requests per instance (cloud.google.com/run, About maximum "
        "concurrent requests): each instance has a setting for the maximum number of requests it may "
        "process simultaneously; it can be raised to at most 1,000 per instance. The default depends on "
        "how the service was created: for new services deployed with the Google Cloud CLI or "
        "Terraform, the default is 80 multiplied by the number of vCPUs allocated to the instance "
        "(the default applies only at service creation, not to later revisions). Services created in "
        "the Google Cloud console get a flat default of 80. Total simultaneous capacity is the "
        "per-instance limit times the number of instances, which is capped by max instances."),
    source_url="https://cloud.google.com/run/docs/about-concurrency",
    source_title="Google Cloud Run docs: Maximum concurrent requests for services",
    source_excerpt_summary="'Maximum concurrent requests per instance': max 1,000; gcloud/Terraform default is 80 x vCPUs; console default 80.",
    notes="80 x 4 = 320 per instance x 5 = 1600. Older/common belief: flat default 80 -> 400.",
)

task(
    id="systems-007", category="autoscaling",
    question=(
        "You run an I/O-bound Modal Function decorated with @modal.concurrent(max_inputs=50) and no "
        "max_containers set. Assume your workspace plan's account-wide container and GPU limits are "
        "high enough not to matter. What is the maximum number of inputs this single Function can be "
        "processing at the same moment? Answer with an integer."),
    answer_type="number", gold=200000,
    reference_passage=(
        "Modal scaling (modal.com docs, Scaling out and Input concurrency): each Modal Function is an "
        "autoscaling pool of containers. By default a container handles one input at a time; with "
        "@modal.concurrent(max_inputs=N) each container may process up to N inputs concurrently "
        "(threads for sync functions, asyncio tasks for async functions), and demand above that "
        "triggers more containers. Limits on total concurrent containers and GPUs depend on the "
        "workspace plan, but independently of plan there is a hard platform cap of four thousand "
        "concurrently running containers for any single Function. max_containers can lower, but not "
        "raise, the number of containers."),
    source_url="https://modal.com/docs/guide/scale",
    source_title="Modal docs: Scaling out",
    source_excerpt_summary="'Scaling Limits': hard limit of 4,000 concurrent containers running for a single Function.",
    notes="4,000 containers x 50 inputs = 200,000.",
)

# --------------------------------------------------------------------------
# Category: quotas_limits (hard quotas & service limits)
# --------------------------------------------------------------------------
task(
    id="systems-008", category="quotas_limits",
    question=(
        "An AWS Lambda function (standard on-demand function, no reserved or provisioned concurrency, "
        "account concurrency quota far above demand) is steadily running 2,000 concurrent executions "
        "when traffic jumps and needs 6,500 concurrent executions. Treat Lambda's per-function "
        "concurrency scaling rate as being replenished continuously and evenly, and assume requests "
        "keep increasing. What is the minimum number of seconds before the function can be running "
        "6,500 concurrent executions? Answer with an integer."),
    answer_type="number", gold=45,
    reference_passage=(
        "AWS Lambda scaling behavior (Lambda Developer Guide, 'Concurrency scaling rate'): in each "
        "Region, each function can add at most 1,000 execution environment instances every 10 "
        "seconds, independently of other functions in the account, until the account concurrency "
        "quota is reached. Lambda makes a best attempt to refill this scaling rate continuously "
        "rather than in a single block every 10 seconds, and unused scaling capacity does not "
        "accumulate. Requests that arrive faster than the function can scale are throttled with HTTP "
        "429. This per-function rate replaced the older account-level model of an initial regional "
        "burst followed by a fixed per-minute increase."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/scaling-behavior.html",
    source_title="AWS Lambda Developer Guide: Lambda scaling behavior",
    source_excerpt_summary="'Concurrency scaling rate': 1,000 execution environment instances every 10 seconds per function; continuous refill note.",
    notes=("Replaces the ambiguous IDEA.md example (0 -> 5,000 gives 40 or 50 s depending on whether "
           "the first 1,000 is available at t=0). Here we start from a steady 2,000 and state the "
           "continuous-refill assumption: 4,500 extra at 100/s = 45 s."),
)

task(
    id="systems-009", category="quotas_limits",
    question=(
        "A provisioned-mode Amazon Kinesis Data Stream must ingest 4,500 records per second, each "
        "record 400 bytes, spread evenly across partition keys. Using the per-shard write limits, "
        "what is the minimum number of shards needed? Answer with an integer."),
    answer_type="number", gold=5,
    reference_passage=(
        "Amazon Kinesis Data Streams quotas (Kinesis Developer Guide, 'Quotas and limits'): in "
        "provisioned capacity mode, throughput is set by the number of shards. Each shard supports "
        "writes of up to 1 MB per second or 1,000 records per second, whichever limit is reached "
        "first, and reads of up to 2 MB per second or 2,000 records per second. A write workload "
        "therefore needs enough shards to satisfy both the byte-rate and the record-rate limit, and "
        "exceeding either produces ProvisionedThroughputExceeded errors. On-demand streams instead "
        "start at 4 MB/s write and scale automatically."),
    source_url="https://docs.aws.amazon.com/streams/latest/dev/service-sizes-and-limits.html",
    source_title="Amazon Kinesis Data Streams: Quotas and limits",
    source_excerpt_summary="'Data stream throughput' row: each shard up to 1 MB/sec or 1,000 records/sec write.",
    notes="Bytes: 1.8 MB/s -> 2 shards; records: 4,500/s -> 5 shards. Byte-only reasoning gives 2.",
)

task(
    id="systems-010", category="quotas_limits",
    question=(
        "An Amazon DynamoDB table in on-demand mode receives writes that all use the same partition "
        "key value (no sort-key sharding, no write sharding). Each item is 2.5 KB. Ignoring "
        "transactions and indexes, what is the maximum sustained number of item writes per second for "
        "that single partition key before throttling, according to the documented per-partition "
        "limit? Answer with an integer (round down)."),
    answer_type="number", gold=333, tolerance=0,
    reference_passage=(
        "Amazon DynamoDB partition design (DynamoDB Developer Guide, 'Designing partition keys'): "
        "every partition is designed to deliver at most 3,000 read units per second and 1,000 write "
        "units per second, and all items with the same partition key value live in the same "
        "partition, so a single hot key cannot exceed these figures. One write unit is one write per "
        "second of an item up to 1 KB; larger items consume additional write units, with item size "
        "rounded up to the next 1 KB. A strongly consistent read unit covers items up to 4 KB. "
        "Spreading writes over more partition key values raises the aggregate ceiling."),
    source_url="https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html",
    source_title="Amazon DynamoDB Developer Guide: Best practices for designing and using partition keys effectively",
    source_excerpt_summary="Opening paragraphs: each partition max 3,000 read units/s and 1,000 write units/s; write unit = 1 KB item.",
    notes="2.5 KB rounds up to 3 WCU; 1,000 / 3 = 333.3 -> 333.",
)

task(
    id="systems-011", category="quotas_limits",
    question=(
        "One AWS Lambda function has two separate event source mappings, each reading its own Amazon "
        "SQS standard queue. Provisioned mode is not enabled and no maximum concurrency is set on "
        "either mapping. The function has no reserved concurrency and the account concurrency quota "
        "has been raised to 5,000. Both queues build up large backlogs at the same time. What is the "
        "maximum total number of concurrent invocations of the function that the two mappings can "
        "drive together? Answer with an integer."),
    answer_type="number", gold=2500, stale_answer=2000,
    reference_passage=(
        "Lambda with Amazon SQS, scaling (Lambda Developer Guide, 'Configuring scaling behavior for "
        "SQS event source mappings'): for a standard queue, Lambda long-polls and, when messages are "
        "available, starts with five concurrent batches. While messages remain, it adds up to 300 "
        "more concurrent invokes per minute. By default an SQS event source mapping can invoke up to "
        "1,250 concurrent function instances; this per-mapping ceiling does not grow when the account "
        "concurrency quota is raised. To go beyond it you must enable provisioned mode, which manages "
        "event pollers explicitly and scales much higher. Maximum concurrency is a per-mapping "
        "setting that can only lower the ceiling, and each mapping on a function has its own."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.html",
    source_title="AWS Lambda Developer Guide: Configuring scaling behavior for SQS event source mappings",
    source_excerpt_summary="First section: +300 concurrent invokes per minute, maximum 1,250 simultaneous invokes per event source mapping; per-mapping maximum concurrency.",
    notes="2 x 1,250 = 2,500 (below the 5,000 account quota). Stale: before the late-2023 SQS ESM scaling change a mapping scaled to about 1,000 concurrent invokes (+60/min), giving 2,000 (author recollection; current values confirmed on page).",
)

task(
    id="systems-012", category="quotas_limits",
    question=(
        "A REST API in Amazon API Gateway (Lambda proxy integration, synchronous) receives a client "
        "POST whose JSON request body is 8 MB. Which statement describes what happens?"),
    answer_type="choice",
    choices=[
        "It succeeds: REST APIs and synchronous Lambda invocations both accept request bodies up to 10 MB, so 8 MB passes end to end.",
        "API Gateway rejects it before invoking Lambda, because REST API request payloads are capped at 6 MB at the gateway itself.",
        "API Gateway accepts it, but the synchronous Lambda invocation fails: Lambda's request payload limit is below 8 MB.",
        "It succeeds only on a Regional API; edge-optimized REST APIs cap request payloads at 256 KB, Regional ones at 10 MB."
    ],
    gold="C",
    reference_passage=(
        "Payload limits on the request path (Amazon API Gateway quotas; AWS Lambda quotas): an API "
        "Gateway REST API accepts request payloads up to 10 MB, a fixed quota that cannot be raised. "
        "Behind it, AWS Lambda applies its own invocation payload quotas: synchronous invocations "
        "allow 6 MB each for the request and for the response (streamed responses may be larger), "
        "while asynchronous invocations allow 1 MB. When API Gateway forwards a request through a "
        "Lambda proxy integration, the event (including the body) is sent as a synchronous "
        "invocation, so the smaller of the limits on the path decides whether a large body gets "
        "through."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
    source_title="AWS Lambda Developer Guide: Lambda quotas (with API Gateway quotas page)",
    source_excerpt_summary="Lambda quotas table 'Invocation payload': 6 MB synchronous; API Gateway REST quotas table 'Payload size 10 MB' (https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-execution-service-limits-table.html).",
    notes="Second source: API Gateway quotas for REST APIs, 'Payload size 10 MB'.",
)

task(
    id="systems-013", category="quotas_limits",
    question=(
        "You need one Modal container with 6 NVIDIA A10 GPUs attached for a tensor-parallel job. "
        "Which request will Modal accept?"),
    answer_type="choice",
    choices=[
        "gpu=\"A10:6\" is not possible; A10 containers support at most 4 GPUs, so change GPU type or count.",
        "gpu=\"A10:6\" works, because every multi-GPU Modal type supports up to 8 GPUs per container, as H100 does.",
        "gpu=\"A10:6\" is not possible; every Modal GPU type is limited to 2 GPUs per container, whatever the model.",
        "gpu=\"A10:6\" works, but the six GPUs may be spread across several physical machines connected by network."
    ],
    gold="A",
    reference_passage=(
        "Modal GPU acceleration (modal.com docs, 'Specifying GPU count'): you request multiple GPUs "
        "per container by appending :n to the gpu argument, for example \"H100:8\". The maximum count "
        "depends on the GPU type: B300, B200, H200, H100, A100, L4, T4 and L40S instances can have up "
        "to eight GPUs per container, while A10 instances allow up to four (96 GB total GPU RAM). All "
        "GPUs in one container are attached to the same physical machine. Requesting more than two "
        "GPUs per container usually means longer queueing before the container is scheduled."),
    source_url="https://modal.com/docs/guide/gpu",
    source_title="Modal docs: GPU acceleration",
    source_excerpt_summary="'Specifying GPU count': up to 8 GPUs for B300/B200/H200/H100/A100/L4/T4/L40S, up to 4 for A10.",
    notes="",
)

task(
    id="systems-014", category="quotas_limits",
    question=(
        "A producer puts 2,000 items, each a 50 KiB serialized object, into the default partition of a "
        "Modal Queue before any consumer reads. Which outcome matches Modal's documented Queue limits?"),
    answer_type="choice",
    choices=[
        "All 2,000 items fit: the only per-partition limits are 5,000 items and 1 MiB per item, and both are met here.",
        "The puts fail on item size, because each Modal Queue item is limited to 32 KiB, well below the 50 KiB objects.",
        "All items fit, because the default partition has no size limit; size limits apply only to keyed partitions.",
        "The partition fills up before all items are stored: its total-size cap is below the ~97.7 MiB needed."
    ],
    gold="D",
    reference_passage=(
        "Modal Queues (modal.com docs, Queues): Queues are distributed FIFO queues backed by a "
        "replicated in-memory store, split into partitions by a string key; the empty key is the "
        "default partition. One Queue can hold up to 100,000 partitions. Each partition may contain "
        "up to 5,000 items, each item can be up to 1 MiB, and each partition may hold at most 64 MiB "
        "in total; these limits apply to the default partition as well. Producers block (or raise "
        "queue.Full with a timeout or block=False) when a partition is full. Partitions expire 24 "
        "hours after the last put by default."),
    source_url="https://modal.com/docs/guide/queues",
    source_title="Modal docs: Queues",
    source_excerpt_summary="'Queues are partitioned by key': 100,000 partitions, 5,000 items each, 1 MiB per item, 64 MiB per partition.",
    notes="2,000 x 50 KiB = 100,000 KiB = 97.7 MiB > 64 MiB.",
)

task(
    id="systems-015", category="quotas_limits",
    question=(
        "A Google Cloud Pub/Sub pull subscription uses all default settings, and the topic has no "
        "topic-level message retention configured. Publishers send a steady 2,000 messages per hour. "
        "The only subscriber goes down and stays down for 10 days, then restarts and drains the "
        "backlog. How many of the messages published during the outage can it still receive? "
        "Answer with an integer."),
    answer_type="number", gold=336000,
    reference_passage=(
        "Pub/Sub resource limits (cloud.google.com/pubsub, Quotas and limits): a subscription, by "
        "default, keeps unacknowledged messages in persistent storage for 7 days measured from each "
        "message's publish time, with no cap on message count. If topic message retention is "
        "configured, messages can be kept for up to 31 days from publication and can be replayed by "
        "seeking. A subscription that has no activity eventually expires (default expiration 31 days). "
        "Individual messages are limited to 10 MB of data, and a single publish request may carry up to 1,000 messages. Retention is measured per message, not from the start of an outage."),
    source_url="https://cloud.google.com/pubsub/quotas",
    source_title="Google Cloud Pub/Sub: Quotas and limits",
    source_excerpt_summary="'Resource limits' table, Subscription row: retains unacknowledged messages for 7 days by default.",
    notes="Only the last 7 days of the outage survive: 7 x 24 x 2,000 = 336,000. Subscription expiry (31 d) does not trigger in 10 days. 480,000 = all 10 days (assumes no expiry).",
)

task(
    id="systems-016", category="quotas_limits",
    question=(
        "An AWS Lambda function runs multi-threaded CPU-bound code that can use exactly two cores. "
        "Using the documented memory-to-vCPU relationship (CPU allocated in linear proportion to "
        "memory), what is the smallest memory setting in MB at which the function gets the "
        "equivalent of two full vCPUs? Answer with an integer."),
    answer_type="number", gold=3538, tolerance=0,
    reference_passage=(
        "AWS Lambda quotas (Lambda Developer Guide, 'Function memory allocation'): functions can be "
        "given between 128 MB and 10,240 MB of memory in 1-MB increments. You cannot pick CPU "
        "directly; Lambda allocates CPU power in proportion to the configured memory, so raising "
        "memory also raises CPU share. At 1,769 MB a function has the equivalent of one vCPU. Below "
        "that point a CPU-bound function gets only a fraction of a core, and above it extra memory "
        "adds CPU that only multi-threaded code can exploit. Lambda reports memory in MB meaning "
        "1,024 KB."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
    source_title="AWS Lambda Developer Guide: Lambda quotas",
    source_excerpt_summary="'Function memory allocation' row note: At 1,769 MB, a function has the equivalent of one vCPU; CPU proportional to memory.",
    notes="2 x 1,769 = 3,538 under the stated linear assumption. Common wrong answers: 2048, 3008, 3584.",
)

# --------------------------------------------------------------------------
# Category: timeouts_retries (timeout / retry / delivery semantics)
# --------------------------------------------------------------------------
task(
    id="systems-017", category="timeouts_retries",
    question=(
        "A worker receives a message from an Amazon SQS standard queue and runs a job that takes 14 "
        "hours. A heartbeat thread calls ChangeMessageVisibility every 10 minutes to push the "
        "visibility timeout further out. What happens?"),
    answer_type="choice",
    choices=[
        "It works: each ChangeMessageVisibility call can set a new timeout of up to 12 hours counted from the time of that call.",
        "It fails: the maximum visibility timeout is 15 minutes, so the heartbeat's extension is rejected after the first call.",
        "It fails: visibility cannot extend past 12 hours from the first receive, so the message reappears mid-job.",
        "It works because in-flight messages never become visible again while some consumer still holds a valid receipt handle."
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "Amazon SQS visibility timeout (SQS Developer Guide, 'Visibility timeout'): after a consumer "
        "receives a message it stays in the queue but is hidden from other consumers for the "
        "visibility timeout (30 seconds by default). A consumer can change the timeout for a message "
        "it holds with ChangeMessageVisibility, for example from a heartbeat. The timeout has a hard "
        "ceiling of twelve hours measured from the moment the message was first received; extending "
        "the timeout does not restart that clock. Work that can exceed the ceiling should be split "
        "into steps or moved to a workflow service such as AWS Step Functions."),
    source_url="https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html",
    source_title="Amazon SQS Developer Guide: Amazon SQS visibility timeout",
    source_excerpt_summary="Best practices: 'maximum limit of 12 hours from when the message is first received. Extending the timeout doesn't reset this 12-hour limit.'",
    notes="Option A is the common misconception.",
)

task(
    id="systems-018", category="timeouts_retries",
    question=(
        "A producer sends a message to an Amazon SQS FIFO queue with MessageDeduplicationId \"order-"
        "981\". Because of network errors it re-sends a message with the same deduplication ID at "
        "90 seconds, 4 minutes, 6 minutes and 13 minutes after the first successful send. The "
        "consumer receives and deletes the first copy immediately. Which re-sends are delivered to "
        "consumers as additional copies?"),
    answer_type="choice",
    choices=[
        "None of them: deduplication IDs are remembered for 24 hours.",
        "The 6-minute and 13-minute re-sends.",
        "Only the 13-minute re-send.",
        "All four, because the first copy was already received and deleted.",
        "The 4-minute, 6-minute and 13-minute re-sends.",
    ],
    gold="B",
    reference_passage=(
        "Amazon SQS FIFO deduplication (SQS Developer Guide, 'Using the message deduplication ID'): "
        "MessageDeduplicationId exists only on FIFO queues. If a message with a given deduplication "
        "ID has been accepted, later messages with the same ID sent within the deduplication interval "
        "are acknowledged to the producer but not delivered to consumers. The interval is five "
        "minutes, measured from when the original message was accepted. Amazon SQS keeps tracking the "
        "ID for the whole interval even after the original message has been received and deleted. "
        "After the interval, a message with the same ID is treated as new."),
    source_url="https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/using-messagededuplicationid-property.html",
    source_title="Amazon SQS Developer Guide: Using the message deduplication ID",
    source_excerpt_summary="First paragraph: 5-minute deduplication window; Note: tracking continues after receive and delete.",
    notes="6-min re-send is outside the first 5-min window and is accepted as new (starting a new window at 6 min); 13 min is 7 min after that, also outside. Times chosen to avoid window-boundary ambiguity.",
)

task(
    id="systems-019", category="timeouts_retries",
    question=(
        "Your team must expose a synchronous AWS Lambda backend whose responses take up to 45 "
        "seconds, using Amazon API Gateway. Which setup can be configured to wait the full 45 seconds "
        "for the integration?"),
    answer_type="choice",
    choices=[
        "A Regional REST API after requesting an integration-timeout quota increase.",
        "An HTTP API with its integration timeout set to 45 seconds.",
        "An edge-optimized REST API after requesting an integration-timeout quota increase.",
        "None: every API Gateway API type has a hard 29-second integration timeout.",
    ],
    gold="A", stale_answer="D",
    reference_passage=(
        "Amazon API Gateway quotas (API Gateway Developer Guide): for REST APIs the integration timeout "
        "is 50 milliseconds to 29 seconds by default for all integration types. For Regional and "
        "private REST APIs this quota is adjustable: you can raise it above 29 seconds through a quota "
        "request, which may require lowering the account's Region-level throttle quota. For "
        "edge-optimized REST APIs the 29-second ceiling is not adjustable. HTTP APIs have a separate, "
        "non-adjustable maximum integration timeout of 30 seconds. WebSocket and REST payloads are "
        "limited to 10 MB."),
    source_url="https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-execution-service-limits-table.html",
    source_title="Amazon API Gateway Developer Guide: Quotas for configuring and running a REST API",
    source_excerpt_summary="Rows 'Integration timeout for Regional / edge-optimized / private APIs' with adjustable Yes*/No/Yes*; HTTP API quotas page: max integration timeout 30 s.",
    notes="HTTP API source: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html. Pre-June-2024 belief: hard 29 s everywhere (D).",
)

task(
    id="systems-020", category="timeouts_retries",
    question=(
        "A Modal web endpoint (@modal.fastapi_endpoint) is backed by a Function with timeout=600, and "
        "a particular request takes 200 seconds to compute. The client calls it with plain `curl` "
        "(no -L / redirect following). What does the client get back?"),
    answer_type="choice",
    choices=[
        "HTTP 200 with the full result body after about 200 seconds, once the Function returns.",
        "An HTTP 303 redirect to a result URL, sent before the Function finishes.",
        "HTTP 504 Gateway Timeout after 60 seconds, the default proxy timeout for web endpoints.",
        "HTTP 408 Request Timeout after 150 seconds, and the underlying function call is cancelled."
    ],
    gold="B",
    reference_passage=(
        "Modal web function request timeouts (modal.com docs, 'Request timeouts'): all web function "
        "types (fastapi_endpoint, asgi_app, wsgi_app, web_server) enforce a maximum HTTP request time "
        "of 150 seconds, even though the underlying Function may have a longer execution timeout. If "
        "the Function has not finished by then, Modal does not cancel it; instead it answers with a "
        "redirect pointing at the original URL plus a special query parameter identifying that "
        "request, and loading that URL blocks until the result is ready. Clients must follow "
        "redirects to get the body (browsers allow about 20 hops). Long jobs can alternatively be "
        "spawned and polled by call ID."),
    source_url="https://modal.com/docs/guide/webhook-timeouts",
    source_title="Modal docs: Request timeouts",
    source_excerpt_summary="First paragraphs: 150 s max HTTP request timeout; 303 redirect to result URL; curl needs -L.",
    notes="Passage says 'redirect' but not the status code or the option text.",
)

task(
    id="systems-021", category="timeouts_retries",
    question=(
        "A Modal Function is declared with @app.function(timeout=600, retries=modal.Retries(max_retries=2)). "
        "Because of a bug, every attempt hangs forever. Ignoring scheduling time and retry delays, "
        "at least how many seconds of execution time will it accumulate before the caller sees "
        "modal.exception.FunctionTimeoutError? Answer with an integer."),
    answer_type="number", gold=1800,
    reference_passage=(
        "Modal timeouts (modal.com docs, Timeouts): every Function execution has an execution timeout "
        "(five minutes unless configured, configurable from 1 second to 24 hours). The timeout counts "
        "only time your code is executing, not scheduling time. It applies per execution attempt: when "
        "a Function is configured with modal.Retries, each retry starts a fresh timeout. A timeout "
        "counts as a failure and is retried like other failures; only after the retries are exhausted "
        "is modal.exception.FunctionTimeoutError raised to the caller. max_retries is the number of "
        "retries after the first failed attempt."),
    source_url="https://modal.com/docs/guide/timeouts",
    source_title="Modal docs: Timeouts",
    source_excerpt_summary="Paragraph after first example: timeout is per execution attempt; 100 s timeout with 3 retries runs at least 400 s.",
    notes="1 initial + 2 retries = 3 attempts x 600 s = 1800 s.",
)

task(
    id="systems-022", category="timeouts_retries",
    question=(
        "A Modal Function uses retries=modal.Retries(max_retries=8) with every other Retries parameter "
        "left at its default. Each attempt fails instantly. What is the total time, in seconds, spent "
        "waiting between attempts before the final failure is reported (sum of all retry delays)? "
        "Answer with an integer."),
    answer_type="number", gold=183,
    reference_passage=(
        "modal.Retries (Modal SDK reference): a retry policy is built from max_retries (number of "
        "retries after failures), initial_delay (seconds before the first retry), backoff_coefficient "
        "(multiplier applied to the delay after each attempt; 1.0 gives a fixed delay) and max_delay "
        "(an upper cap on any single delay). The defaults are an initial delay of one second, a "
        "coefficient of two, so delays double after each failure, and a cap of one minute. Passing a "
        "plain integer, as in retries=3, instead gives a fixed one-second delay between attempts."),
    source_url="https://modal.com/docs/reference/modal.Retries",
    source_title="Modal SDK reference: modal.Retries",
    source_excerpt_summary="__init__ signature: backoff_coefficient=2.0, initial_delay=1.0, max_delay=60.0; parameter descriptions.",
    notes="Delays 1,2,4,8,16,32,60(capped 64),60(capped 128) = 183. Integer retries fixed 1 s delay from the Failures and retries guide.",
)

task(
    id="systems-023", category="timeouts_retries",
    question=(
        "A Modal Function is declared with a plain @app.function() (no timeout argument). Inside one "
        "call it processes a list of items sequentially, each taking exactly 40 seconds of execution, "
        "with no other overhead. How many items finish before the call is terminated for exceeding its "
        "timeout? Answer with an integer."),
    answer_type="number", gold=7,
    reference_passage=(
        "Modal timeouts (modal.com docs, Timeouts): all Modal Function executions have a default "
        "execution timeout of five minutes, which can be configured with the timeout argument to any "
        "value between 1 second and 24 hours. The duration measures only the time your code is "
        "executing in Modal, not scheduling time. Functions run for at least their timeout but may "
        "run a few seconds longer, so code that needs precise cutoffs should implement its own "
        "deadline. After retries are exhausted the caller receives "
        "modal.exception.FunctionTimeoutError. Container startup has its own startup_timeout."),
    source_url="https://modal.com/docs/guide/timeouts",
    source_title="Modal docs: Timeouts",
    source_excerpt_summary="First sentence: default execution timeout of 300 seconds (5 minutes), range 1 s to 24 h.",
    notes="300 / 40 = 7.5 -> 7 complete. Lambda-style belief (900 s / 15 min) would give 22.",
)

task(
    id="systems-024", category="timeouts_retries",
    question=(
        "A Pub/Sub push subscription delivers messages to a Cloud Run service whose request timeout is "
        "set to 3600 seconds. Each message takes 15 minutes to process before the service returns "
        "HTTP 200. Which describes the outcome?"),
    answer_type="choice",
    choices=[
        "Works: Pub/Sub keeps waiting for the HTTP response for as long as the Cloud Run service's request timeout allows.",
        "Fails: Cloud Run request timeouts cannot exceed 15 minutes, so the 3600-second setting is rejected at deploy time.",
        "Works only after raising the subscription's acknowledgment deadline to 3600 seconds to match the service timeout.",
        "Fails: the push ack deadline maxes out at 10 minutes, so Pub/Sub redelivers while the first copy is still running."
    ],
    gold="D",
    reference_passage=(
        "Cloud Run request timeout (cloud.google.com/run, 'Configure request timeout'): a Cloud Run "
        "service's request timeout defaults to 5 minutes and can be raised to 60 minutes; Google "
        "recommends retries and reconnect tolerance for timeouts above 15 minutes. Callers have "
        "their own limits: Pub/Sub push subscriptions, whether direct or via Eventarc, have a default "
        "acknowledgment deadline of 10 seconds and a maximum of 600 seconds. For a push subscription "
        "the HTTP success response is the acknowledgment; if it does not arrive within the deadline, "
        "the message is considered unacknowledged and is sent again."),
    source_url="https://cloud.google.com/run/docs/configuring/request-timeout",
    source_title="Google Cloud Run docs: Configure request timeout for services",
    source_excerpt_summary="Bullet list of caller timeouts: Pub/Sub push default ack deadline 10 s, max 10 minutes (600 s).",
    notes="",
)

task(
    id="systems-025", category="timeouts_retries",
    question=(
        "An AWS Lambda function is invoked asynchronously (InvocationType=Event) with default "
        "asynchronous error-handling settings and no destinations. The function code always throws an "
        "error. How many times in total will Lambda run the function for one event (including the "
        "first attempt)? Answer with an integer."),
    answer_type="number", gold=3,
    reference_passage=(
        "Lambda asynchronous invocation error handling (Lambda Developer Guide): Lambda places "
        "asynchronous events in its own internal queue. If the function returns an error, Lambda "
        "retries by default; the first retry waits about one minute and the next about two minutes. "
        "The default number of retries is two, configurable down to zero. Separately, if the function "
        "is throttled or the service errors, Lambda keeps retrying for up to six hours (the default "
        "maximum event age) with exponential backoff from 1 second up to 5 minutes. Discarded events "
        "can be captured with an on-failure destination or a dead-letter queue."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-error-handling.html",
    source_title="AWS Lambda Developer Guide: How Lambda handles errors and retries with asynchronous invocation",
    source_excerpt_summary="First paragraph: by default Lambda attempts to run it two more times, one-minute then two-minute wait.",
    notes="1 + 2 retries = 3. DROPPED in quality pass: widely known default, likely near-ceiling closed-book, so it adds little signal.",
    _drop=True,
)

task(
    id="systems-026", category="timeouts_retries",
    question=(
        "An idle Google Cloud Run service instance (default settings) is being shut down and receives "
        "SIGTERM. The app traps SIGTERM and starts flushing buffered telemetry at a steady 1,500 "
        "records per second; the full flush would take 20 seconds. Assume the flush starts the "
        "instant SIGTERM arrives and stops when the instance is stopped. How many records are flushed "
        "before the instance is stopped? Answer with an integer."),
    answer_type="number", gold=15000, stale_answer=30000,
    reference_passage=(
        "Cloud Run instance shutdown (cloud.google.com/run, 'Billing settings for services'): idle "
        "instances, including those kept warm by minimum instances, can be shut down at any time. To "
        "finish outstanding work before the container is terminated, trap SIGTERM; Cloud Run then "
        "gives the instance a grace time of ten seconds before it is stopped. This is shorter than a "
        "Kubernetes pod's default terminationGracePeriodSeconds of thirty seconds (kubernetes.io, Pod "
        "Lifecycle), and the service request timeout governs requests, not shutdown hooks, so long "
        "cleanup should be done incrementally while serving rather than deferred to shutdown."),
    source_url="https://cloud.google.com/run/docs/configuring/billing-settings",
    source_title="Google Cloud Run docs: Billing settings for services",
    source_excerpt_summary="'Background execution considerations': trap SIGTERM to give an instance 10 seconds grace time before it is stopped.",
    notes="10 s x 1,500 = 15,000. Kubernetes-style 30 s grace would allow the full 20 s flush (30,000 records), recorded as stale_answer. Reworked from a choice item whose passage restated the correct option.",
)

# --------------------------------------------------------------------------
# Category: billing_cost (billing granularity & cost rules)
# --------------------------------------------------------------------------
task(
    id="systems-027", category="billing_cost",
    question=(
        "Under AWS Lambda's billing rules, an on-demand invocation of a Python function "
        "packaged as a ZIP file (managed runtime, no SnapStart, no provisioned concurrency) has a cold "
        "start. The REPORT log shows Duration: 412.30 ms and Init Duration: 287.55 ms. What Billed "
        "Duration in milliseconds will be reported? Answer with an integer."),
    answer_type="number", gold=700, stale_answer=413,
    reference_passage=(
        "AWS Lambda INIT phase billing (AWS Compute Blog, 'AWS Lambda standardizes billing for INIT "
        "Phase'): Lambda bills duration in 1-millisecond increments, rounding up. Historically, for "
        "on-demand invocations of functions using managed runtimes packaged as ZIP archives, the "
        "INIT (cold-start initialization) phase was not included in Billed Duration, whereas custom "
        "runtimes, container (OCI) images and provisioned concurrency already included it. Effective "
        "August 1, 2025, AWS bills the INIT phase for all configurations: the INIT duration is added "
        "to the invoke duration in Billed Duration for those ZIP/managed-runtime functions too, at "
        "standard duration rates."),
    source_url="https://aws.amazon.com/blogs/compute/aws-lambda-standardizes-billing-for-init-phase/",
    source_title="AWS Compute Blog: AWS Lambda standardizes billing for INIT Phase",
    source_excerpt_summary="Intro and example REPORT lines: from Aug 1 2025 INIT duration included in Billed Duration for ZIP managed-runtime functions.",
    notes="412.30 + 287.55 = 699.85 -> rounded up to 700. Pre-Aug-2025: 413.",
)

task(
    id="systems-028", category="billing_cost",
    question=(
        "A Modal Function requests memory=16384 (MiB) and ephemeral_disk=1048576 (MiB, i.e. 1 TiB). "
        "For billing purposes, what is the effective memory request in GiB? Answer with a number."),
    answer_type="number", gold=51.2, tolerance=0.05,
    reference_passage=(
        "Modal resources and billing (modal.com docs, 'Configuring CPU, memory, and disk'): each "
        "container requests 0.125 CPU cores and 128 MiB of memory by default and may use more if the "
        "worker has spare capacity; you are charged for whichever is higher, the request or actual "
        "usage. Larger local disk is requested with ephemeral_disk (default per-container quota 512 "
        "GiB, maximum 3 TiB). Disk is not billed separately: a disk request is billed by raising the "
        "memory request in a fixed 20-to-1 ratio of disk to memory, unless the memory request is "
        "already higher than that. For example, 500 GiB of disk implies a 25 GiB memory request."),
    source_url="https://modal.com/docs/guide/resources",
    source_title="Modal docs: Configuring CPU, memory, and disk",
    source_excerpt_summary="'Billing': Disk requests are billed by increasing the memory request at a 20:1 ratio (500 GiB disk -> 25 GiB memory).",
    notes="1024 GiB / 20 = 51.2 GiB > 16 GiB requested, so 51.2.",
)

task(
    id="systems-029", category="billing_cost",
    question=(
        "A CPU-only Modal Function uses default resource settings (no cpu or memory argument). A "
        "container runs for exactly one hour and its measured CPU usage averages 0.05 physical cores "
        "throughout. How many CPU core-hours are billed for that container? Answer with a number."),
    answer_type="number", gold=0.125, tolerance=0.001,
    reference_passage=(
        "Modal resource billing (modal.com docs, 'Configuring CPU, memory, and disk'): every Modal "
        "Function or Sandbox container has a default CPU request of one eighth of a physical core and "
        "a default memory request of 128 MiB. Containers may burst above the request when the worker "
        "has spare capacity, up to a default CPU limit of 16 cores above the request. For CPU and "
        "memory you are charged for whichever is higher at any moment: the amount you requested or "
        "the amount you actually use. Requests are expressed in physical cores, not vCPUs."),
    source_url="https://modal.com/docs/guide/resources",
    source_title="Modal docs: Configuring CPU, memory, and disk",
    source_excerpt_summary="First paragraph (default 0.125 cores, 128 MiB) and 'Billing' (charged on the higher of request or usage).",
    notes="max(0.125, 0.05) x 1 h = 0.125.",
)

task(
    id="systems-030", category="billing_cost",
    question=(
        "A Cloud Run service uses the default billing setting. After returning each HTTP response, "
        "the code starts a background goroutine that uploads logs for about 30 seconds. Traffic is "
        "sporadic, so instances are often idle between requests. Which statement is correct?"),
    answer_type="choice",
    choices=[
        "The default is instance-based billing, so CPU stays allocated after the response and the upload runs normally; you pay for the whole instance lifetime.",
        "Cloud Run bills each request with a 100 ms minimum, and any background work after the response is billed at that same per-request rate, so it runs normally.",
        "The default is request-based billing: CPU is allocated only while requests are processed, so the upload may be starved; switch to instance-based billing.",
        "Cloud Run jobs and services share the same default billing setting, so moving the upload into a Cloud Run job would not change anything."
    ],
    gold="C",
    reference_passage=(
        "Cloud Run billing settings (cloud.google.com/run, 'Billing settings for services'): services "
        "have two billing settings. With request-based billing, instances are charged only while "
        "processing requests and while starting and shutting down, and CPU is allocated only during "
        "request processing; this setting was formerly called 'CPU only allocated during request "
        "processing' and is what you get unless you change it. With instance-based billing (formerly "
        "'CPU always allocated'), you pay for the whole instance lifecycle and CPU stays available, "
        "which suits background work after a response. Cloud Run jobs always use instance-based "
        "billing."),
    source_url="https://cloud.google.com/run/docs/configuring/billing-settings",
    source_title="Google Cloud Run docs: Billing settings for services",
    source_excerpt_summary="Top of page: request-based billing (default) vs instance-based billing; jobs always instance-based.",
    notes="",
)

# --------------------------------------------------------------------------
# Category: recent_changes (value changed 2023-2026; stale answer recorded)
# --------------------------------------------------------------------------
task(
    id="systems-031", category="recent_changes",
    question=(
        "A service sends JSON messages of up to 900 KB to an Amazon SQS standard queue. What is the "
        "simplest correct design?"),
    answer_type="choice",
    choices=[
        "Use the SQS Extended Client Library to store payloads in S3, because SQS messages are capped at 256 KiB.",
        "Split each message into four chunks, because the cap is 256 KiB and the Extended Client only works with FIFO queues.",
        "Switch to a FIFO queue, which allows larger messages than standard queues do.",
        "Send the messages directly to the standard queue; they fit within the SQS maximum message size."
    ],
    gold="D", stale_answer="A",
    reference_passage=(
        "Amazon SQS message quotas (SQS Developer Guide, 'Amazon SQS message quotas'): the message "
        "size quota runs from a minimum of 1 byte to a maximum of 1,048,576 bytes (1 MiB), and the "
        "quota is the same for standard and FIFO queues. Message bodies may contain XML, JSON or "
        "unformatted text. Payloads above the maximum can be sent with the Amazon SQS Extended Client "
        "Library for Java or Python, which stores the body in Amazon S3 (up to 2 GB) and puts a "
        "reference in the message; that library works only with synchronous clients."),
    source_url="https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.html",
    source_title="Amazon SQS Developer Guide: Amazon SQS message quotas",
    source_excerpt_summary="'Message size' row: minimum 1 byte, maximum 1,048,576 bytes (1 MiB).",
    notes="Max raised from 256 KiB to 1 MiB in August 2025; 256 KiB is the widely memorised value.",
)

task(
    id="systems-032", category="recent_changes",
    question=(
        "You plan to run a nightly report as a single synchronous invocation of a standard on-demand "
        "AWS Lambda function (not Lambda Managed Instances). The report takes 22 minutes. Can it "
        "run in one invocation?"),
    answer_type="choice",
    choices=[
        "No: Lambda's maximum function timeout is 900 seconds (15 minutes).",
        "No: synchronous invocations are capped at 5 minutes; only async invocations can run longer.",
        "Yes: the maximum function timeout is long enough for a 22-minute run.",
        "Yes, but only by enabling SnapStart, which lifts the timeout to 60 minutes."
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "AWS Lambda quotas (Lambda Developer Guide, 'Lambda quotas'): the function timeout quota is "
        "1,800 seconds, i.e. code can run for up to thirty minutes in a single invocation. Functions "
        "using AWS Lambda Managed Instances may run longer (up to 90 minutes) when invoked "
        "asynchronously or through most event source mappings. A single function can be given up to "
        "10,240 MB of memory. These configuration limits are hard quotas that cannot be raised "
        "through Service Quotas. Work that may exceed the timeout should be split into smaller "
        "invocations or orchestrated with a workflow service."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
    source_title="AWS Lambda Developer Guide: Lambda quotas",
    source_excerpt_summary="Intro paragraph and 'Function timeout' row: 1,800 seconds (30 minutes).",
    notes="The long-standing 900 s (15 min) limit is the stale value; page read 2026-12-05 shows 1,800 s.",
)

task(
    id="systems-033", category="recent_changes",
    question=(
        "An AWS Lambda function consumes an Amazon SQS queue through an event source mapping. The "
        "function's timeout is set to the maximum Lambda allows for a standard on-demand "
        "function. Following AWS's documented recommendation, what is the minimum visibility timeout, "
        "in seconds, to set on the source queue? Answer with an integer."),
    answer_type="number", gold=10800, stale_answer=5400,
    reference_passage=(
        "Lambda with SQS (Lambda Developer Guide, 'Creating and configuring an Amazon SQS event source "
        "mapping'): to give the function time to process each batch, set the source queue's "
        "visibility timeout to at least six times the function's configured timeout; the margin lets "
        "Lambda retry if the function is throttled while processing a batch. The function timeout "
        "must not exceed the queue's visibility timeout. Separately, the Lambda quotas page lists the "
        "maximum function timeout for standard functions as thirty minutes; Managed Instances functions "
        "invoked through event source mappings can run longer, but this guidance assumes a standard function."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html",
    source_title="AWS Lambda Developer Guide: Creating and configuring an Amazon SQS event source mapping",
    source_excerpt_summary="'Configuring a queue to use with Lambda': visibility timeout at least six times the function timeout; max timeout from the Lambda quotas page.",
    notes="6 x 1,800 = 10,800 s (3 h). Stale belief (900 s max) gives 5,400. Second source: https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
)

task(
    id="systems-034", category="recent_changes",
    question=(
        "A Kubernetes node (v1.34 cluster, all kube-controller-manager flags at defaults) loses "
        "network connectivity at t=0, so its kubelet stops renewing its heartbeat. Pods on it have no "
        "custom tolerations (only those Kubernetes adds automatically). Assuming the node's last "
        "heartbeat was at t=0 and the controller reacts instantly, at what time t (seconds) "
        "will those pods be evicted? Answer with an integer."),
    answer_type="number", gold=350, stale_answer=340,
    reference_passage=(
        "Kubernetes node failure handling. kube-controller-manager reference (kubernetes.io): "
        "--node-monitor-grace-period is how long a running node may be unresponsive before the node "
        "lifecycle controller marks it unhealthy (Ready=Unknown) and taints it "
        "node.kubernetes.io/unreachable; its default was raised by ten seconds in v1.32 to exceed "
        "the HTTP/2 ping plus read-idle timeouts, from the long-documented forty seconds. Taints and "
        "Tolerations (kubernetes.io): unless set explicitly, Kubernetes adds tolerations for "
        "not-ready and unreachable with tolerationSeconds of five minutes, so pods stay bound that "
        "long after the taint appears and are then evicted."),
    source_url="https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/",
    source_title="Kubernetes docs: kube-controller-manager reference (and Taints and Tolerations)",
    source_excerpt_summary="'--node-monitor-grace-period duration Default: 50s'; Taints page: automatic tolerationSeconds=300 for not-ready/unreachable.",
    notes="50 + 300 = 350. Pre-1.32 default 40 s gives 340. Change: kubernetes/kubernetes PR #126287 (merged 2024-08-14, release 1.32). Taints source: https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/",
)

task(
    id="systems-035", category="recent_changes",
    question=(
        "A producer writes individual 4 MiB records (before base64 encoding) to an Amazon Kinesis Data "
        "Stream using PutRecord. What happens?"),
    answer_type="choice",
    choices=[
        "Accepted: the record payload limit is large enough, and Kinesis absorbs occasional large records.",
        "Rejected: the maximum record data payload is 1 MiB, so records must be split or offloaded to S3.",
        "Accepted only on on-demand streams; provisioned-mode streams still cap each record at 1 MiB.",
        "Rejected: PutRecord is limited to 256 KiB per record; only the PutRecords batch API accepts larger records."
    ],
    gold="A", stale_answer="B",
    reference_passage=(
        "Amazon Kinesis Data Streams quotas (Kinesis Developer Guide, 'Quotas and limits'): the "
        "maximum size of a record's data payload before base64 encoding is 10 MiB, and a single "
        "PutRecords request may be up to 10 MiB in total. Kinesis is designed to handle intermittent "
        "large records between 1 and 10 MiB using burst capacity; sustained throughput is still "
        "bounded by each shard's write limit of 1 MB per second or 1,000 records per second. Each "
        "GetRecords call can return up to 10 MiB from a shard."),
    source_url="https://docs.aws.amazon.com/streams/latest/dev/service-sizes-and-limits.html",
    source_title="Amazon Kinesis Data Streams: Quotas and limits",
    source_excerpt_summary="'Data payload' row: maximum data payload of a record before base64 encoding is up to 10 MiB.",
    notes="Long-standing limit was 1 MiB (raised to 10 MiB; AWS announcement in 2025 per author recollection, current value confirmed on page). 1 MiB is the memorised value.",
)

task(
    id="systems-036", category="recent_changes",
    question=(
        "An application invokes an AWS Lambda function asynchronously (InvocationType=Event) with an "
        "event payload of 700 KB. What happens?"),
    answer_type="choice",
    choices=[
        "The invocation is rejected because asynchronous payloads are limited to 256 KB.",
        "The invocation is rejected because all Lambda invocation payloads are limited to 512 KB.",
        "The invocation is accepted only if switched to synchronous (RequestResponse), whose limit is 6 MB.",
        "The invocation is accepted because the asynchronous payload limit is larger than 700 KB."
    ],
    gold="D", stale_answer="A",
    reference_passage=(
        "AWS Lambda quotas (Lambda Developer Guide, 'Invocation payload (request and response)'): "
        "synchronous invocations allow 6 MB each for request and response, and streamed responses can "
        "be up to 200 MB. Asynchronous invocations have a separate quota of 1 MB per event. The "
        "combined size of the request line and header values is limited to 1 MB. These are hard "
        "limits that cannot be increased; larger data should be passed by reference (for example an "
        "S3 object key). Asynchronous events are queued by Lambda and retried on error by default."),
    source_url="https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html",
    source_title="AWS Lambda Developer Guide: Lambda quotas",
    source_excerpt_summary="'Invocation payload' row: 6 MB synchronous, 1 MB asynchronous.",
    notes="Long-standing async limit was 256 KB (raised to 1 MB; AWS announcement in late 2025 per author recollection, current value confirmed on page).",
)


def main():
    ver = {}
    vpath = HERE / "verification.jsonl"
    if vpath.exists():
        for line in vpath.read_text().splitlines():
            if line.strip():
                v = json.loads(line)
                ver[v["id"]] = v
    keep = [t for t in T if not t.get("_drop")]
    with open(HERE / "tasks.jsonl", "w") as f:
        for t in keep:
            t = dict(t)
            t["verified"] = bool(ver.get(t["id"], {}).get("agrees") is True)
            order = ["id", "category", "question", "answer_type", "choices", "gold", "tolerance",
                     "stale_answer", "reference_passage", "source_url", "source_title",
                     "source_excerpt_summary", "verified", "notes"]
            out = {k: t[k] for k in order if k in t}
            f.write(json.dumps(out, ensure_ascii=False) + "\n")
    print(f"wrote {len(keep)} tasks")


if __name__ == "__main__":
    main()
