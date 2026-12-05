# Failure examples — suite `systems`

_A wrong in majority of repeats + B correct in majority (knowledge gap closed by passage)_

### systems-006 — model `deepseek-v4.1-flash`
- category: autoscaling
- question: A Google Cloud Run service is created for the first time with `gcloud run deploy`, with --cpu=4 and --max-instances=5, and the concurrency flag is not set. Under Cloud Run's documented default, what is the maximum number of requests the service can process simultaneously across all instances? Answer
- gold: `1600`
- stale_answer: `400`
- A response (repeat 0, tail): ANSWER: 400
- B parsed answer: `1600`

### systems-006 — model `glm-5.4`
- category: autoscaling
- question: A Google Cloud Run service is created for the first time with `gcloud run deploy`, with --cpu=4 and --max-instances=5, and the concurrency flag is not set. Under Cloud Run's documented default, what is the maximum number of requests the service can process simultaneously across all instances? Answer
- gold: `1600`
- stale_answer: `400`
- A response (repeat 0, tail): Default concurrency is 80 per instance; with 5 max instances: 80 × 5 = 400. ⏎  ⏎ ANSWER: 400
- B parsed answer: `1600`

### systems-006 — model `inkling-2-small`
- category: autoscaling
- question: A Google Cloud Run service is created for the first time with `gcloud run deploy`, with --cpu=4 and --max-instances=5, and the concurrency flag is not set. Under Cloud Run's documented default, what is the maximum number of requests the service can process simultaneously across all instances? Answer
- gold: `1600`
- stale_answer: `400`
- A response (repeat 0, tail): Cloud Run’s documented default concurrency is 80 requests per instance. With up to 5 instances: 80 × 5 = 400. ⏎  ⏎ ANSWER: 400
- B parsed answer: `1600`

### systems-006 — model `kimi-k3.1-pro`
- category: autoscaling
- question: A Google Cloud Run service is created for the first time with `gcloud run deploy`, with --cpu=4 and --max-instances=5, and the concurrency flag is not set. Under Cloud Run's documented default, what is the maximum number of requests the service can process simultaneously across all instances? Answer
- gold: `1600`
- stale_answer: `400`
- A response (repeat 0, tail): ANSWER: 5000
- B parsed answer: `1600`

### systems-007 — model `deepseek-v4.1-flash`
- category: autoscaling
- question: You run an I/O-bound Modal Function decorated with @modal.concurrent(max_inputs=50) and no max_containers set. Assume your workspace plan's account-wide container and GPU limits are high enough not to matter. What is the maximum number of inputs this single Function can be processing at the same mom
- gold: `200000`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: 50
- B parsed answer: `200000`

### systems-007 — model `glm-5.4`
- category: autoscaling
- question: You run an I/O-bound Modal Function decorated with @modal.concurrent(max_inputs=50) and no max_containers set. Assume your workspace plan's account-wide container and GPU limits are high enough not to matter. What is the maximum number of inputs this single Function can be processing at the same mom
- gold: `200000`
- stale_answer: —
- A response (repeat 0, tail): With `max_inputs=50`, each container can process up to 50 inputs concurrently. Since `max_containers` is not set (and account-wide limits are excluded from consideration), Modal can scale out to an unlimited number of containers, each handling 50 inputs. Therefore, there is no finite maximum — the number of inputs processed simultaneously is unbounded, scaling with demand. ⏎  ⏎ ANSWER: unbounded
- B parsed answer: `200000`

### systems-007 — model `inkling-2-small`
- category: autoscaling
- question: You run an I/O-bound Modal Function decorated with @modal.concurrent(max_inputs=50) and no max_containers set. Assume your workspace plan's account-wide container and GPU limits are high enough not to matter. What is the maximum number of inputs this single Function can be processing at the same mom
- gold: `200000`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: 5000
- B parsed answer: `200000`

### systems-007 — model `kimi-k3.1-pro`
- category: autoscaling
- question: You run an I/O-bound Modal Function decorated with @modal.concurrent(max_inputs=50) and no max_containers set. Assume your workspace plan's account-wide container and GPU limits are high enough not to matter. What is the maximum number of inputs this single Function can be processing at the same mom
- gold: `200000`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: 500
- B parsed answer: `200000`

### systems-008 — model `glm-5.4`
- category: quotas_limits
- question: An AWS Lambda function (standard on-demand function, no reserved or provisioned concurrency, account concurrency quota far above demand) is steadily running 2,000 concurrent executions when traffic jumps and needs 6,500 concurrent executions. Treat Lambda's per-function concurrency scaling rate as b
- gold: `45`
- stale_answer: —
- A response (repeat 0, tail): Lambda scales at 1,000 new concurrent executions per second (after the initial burst, which is already exceeded here). The function needs 6,500 − 2,000 = 4,500 additional concurrent executions. ⏎  ⏎ 4,500 ÷ 1,000 = 4.5 seconds. Since the answer must be an integer representing whole seconds, the function reaches 6,500 concurrent executions during the 5th second. ⏎  ⏎ ANSWER: 5
- B parsed answer: `45`

### systems-011 — model `deepseek-v4.1-flash`
- category: quotas_limits
- question: One AWS Lambda function has two separate event source mappings, each reading its own Amazon SQS standard queue. Provisioned mode is not enabled and no maximum concurrency is set on either mapping. The function has no reserved concurrency and the account concurrency quota has been raised to 5,000. Bo
- gold: `2500`
- stale_answer: `2000`
- A response (repeat 0, tail): ANSWER: 2000
- B parsed answer: `2500`

### systems-011 — model `glm-5.4`
- category: quotas_limits
- question: One AWS Lambda function has two separate event source mappings, each reading its own Amazon SQS standard queue. Provisioned mode is not enabled and no maximum concurrency is set on either mapping. The function has no reserved concurrency and the account concurrency quota has been raised to 5,000. Bo
- gold: `2500`
- stale_answer: `2000`
- A response (repeat 0, tail): Each event source mapping without a maximum concurrency limit can scale up to the function's available concurrency. Since there's no reserved concurrency, the function can use the full account quota of 5,000. The two mappings compete for the same pool, so together they're capped at the account quota. ⏎  ⏎ ANSWER: 5000
- B parsed answer: `2500`

### systems-011 — model `inkling-2-small`
- category: quotas_limits
- question: One AWS Lambda function has two separate event source mappings, each reading its own Amazon SQS standard queue. Provisioned mode is not enabled and no maximum concurrency is set on either mapping. The function has no reserved concurrency and the account concurrency quota has been raised to 5,000. Bo
- gold: `2500`
- stale_answer: `2000`
- A response (repeat 0, tail): Each standard SQS event source mapping can scale up to 1,000 concurrent invocations when no maximum concurrency or reserved concurrency is set. With two mappings and a 5,000 account quota, the total is 2,000. ⏎  ⏎ ANSWER: 2000
- B parsed answer: `2500`

### systems-011 — model `kimi-k3.1-pro`
- category: quotas_limits
- question: One AWS Lambda function has two separate event source mappings, each reading its own Amazon SQS standard queue. Provisioned mode is not enabled and no maximum concurrency is set on either mapping. The function has no reserved concurrency and the account concurrency quota has been raised to 5,000. Bo
- gold: `2500`
- stale_answer: `2000`
- A response (repeat 0, tail): ANSWER: 2000
- B parsed answer: `2500`

### systems-014 — model `deepseek-v4.1-flash`
- category: quotas_limits
- question: A producer puts 2,000 items, each a 50 KiB serialized object, into the default partition of a Modal Queue before any consumer reads. Which outcome matches Modal's documented Queue limits?
- gold: `D`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: D
- B parsed answer: `D`

### systems-017 — model `glm-5.4`
- category: timeouts_retries
- question: A worker receives a message from an Amazon SQS standard queue and runs a job that takes 14 hours. A heartbeat thread calls ChangeMessageVisibility every 10 minutes to push the visibility timeout further out. What happens?
- gold: `C`
- stale_answer: `A`
- A response (repeat 0, tail): The maximum visibility timeout for a message is 12 hours, and this cap applies from the time the message was first received — calling ChangeMessageVisibility repeatedly cannot extend visibility beyond 12 hours from the initial receive. So with a 14-hour job, the message becomes visible again around hour 12 and can be picked up by another worker. ⏎  ⏎ ANSWER: C
- B parsed answer: `C`

### systems-019 — model `glm-5.4`
- category: timeouts_retries
- question: Your team must expose a synchronous AWS Lambda backend whose responses take up to 45 seconds, using Amazon API Gateway. Which setup can be configured to wait the full 45 seconds for the integration?
- gold: `A`
- stale_answer: `D`
- A response (repeat 0, tail): ANSWER: D
- B parsed answer: `A`

### systems-020 — model `glm-5.4`
- category: timeouts_retries
- question: A Modal web endpoint (@modal.fastapi_endpoint) is backed by a Function with timeout=600, and a particular request takes 200 seconds to compute. The client calls it with plain `curl` (no -L / redirect following). What does the client get back?
- gold: `B`
- stale_answer: —
- A response (repeat 0, tail): Modal web endpoints use a streaming proxy that keeps the connection open while the Function computes — there's no 60s proxy cutoff, and no redirect (303 redirects only occur for async/asgi-web-endpoint patterns or when using `modal enable output`-style flows, not plain fastapi endpoints). The request simply blocks until the Function returns, well within the 600s timeout. ⏎  ⏎ ANSWER: A
- B parsed answer: `B`

### systems-022 — model `glm-5.4`
- category: timeouts_retries
- question: A Modal Function uses retries=modal.Retries(max_retries=8) with every other Retries parameter left at its default. Each attempt fails instantly. What is the total time, in seconds, spent waiting between attempts before the final failure is reported (sum of all retry delays)? Answer with an integer.
- gold: `183`
- stale_answer: —
- A response (repeat 0, tail): Modal's Retries defaults: initial_delay=1.0, backoff_coefficient=2.0, max_delay=20.0. With 8 retries, delays are 1, 2, 4, 8, 16, 20, 20, 20 → sum = 91. ⏎  ⏎ ANSWER: 91
- B parsed answer: `183`

### systems-027 — model `glm-5.4`
- category: billing_cost
- question: Under AWS Lambda's billing rules, an on-demand invocation of a Python function packaged as a ZIP file (managed runtime, no SnapStart, no provisioned concurrency) has a cold start. The REPORT log shows Duration: 412.30 ms and Init Duration: 287.55 ms. What Billed Duration in milliseconds will be repo
- gold: `700`
- stale_answer: `413`
- A response (repeat 0, tail): Lambda bills only the handler execution duration (Init Duration is not billed), rounded up to the nearest millisecond: 412.30 ms → 413 ms. ⏎  ⏎ ANSWER: 413
- B parsed answer: `700`

### systems-028 — model `deepseek-v4.1-flash`
- category: billing_cost
- question: A Modal Function requests memory=16384 (MiB) and ephemeral_disk=1048576 (MiB, i.e. 1 TiB). For billing purposes, what is the effective memory request in GiB? Answer with a number.
- gold: `51.2`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: 1024
- B parsed answer: `51.2`

### systems-028 — model `glm-5.4`
- category: billing_cost
- question: A Modal Function requests memory=16384 (MiB) and ephemeral_disk=1048576 (MiB, i.e. 1 TiB). For billing purposes, what is the effective memory request in GiB? Answer with a number.
- gold: `51.2`
- stale_answer: —
- A response (repeat 0, tail): Modal bills memory as the maximum of the requested memory and the ephemeral disk size. Here: ⏎  ⏎ - memory = 16384 MiB = 16 GiB ⏎ - ephemeral_disk = 1048576 MiB = 1024 GiB ⏎  ⏎ Effective memory = max(16, 1024) = 1024 GiB. ⏎  ⏎ ANSWER: 1024
- B parsed answer: `51.2`

### systems-028 — model `inkling-2-small`
- category: billing_cost
- question: A Modal Function requests memory=16384 (MiB) and ephemeral_disk=1048576 (MiB, i.e. 1 TiB). For billing purposes, what is the effective memory request in GiB? Answer with a number.
- gold: `51.2`
- stale_answer: —
- A response (repeat 0, tail): For billing, the larger of the memory and ephemeral disk requests is used. 1048576 MiB = 1024 GiB, which exceeds 16384 MiB (16 GiB). ⏎  ⏎ ANSWER: 1024
- B parsed answer: `51.2`

### systems-028 — model `kimi-k3.1-pro`
- category: billing_cost
- question: A Modal Function requests memory=16384 (MiB) and ephemeral_disk=1048576 (MiB, i.e. 1 TiB). For billing purposes, what is the effective memory request in GiB? Answer with a number.
- gold: `51.2`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: 144
- B parsed answer: `51.2`

### systems-031 — model `glm-5.4`
- category: recent_changes
- question: A service sends JSON messages of up to 900 KB to an Amazon SQS standard queue. What is the simplest correct design?
- gold: `D`
- stale_answer: `A`
- A response (repeat 0, tail): SQS messages are capped at 256 KiB for both standard and FIFO queues. A 900 KB message exceeds this, so the simplest correct approach is the SQS Extended Client Library, which stores the payload in S3 and sends a reference via SQS. It works with standard queues, so B and C are wrong, and D fails because the message exceeds the limit. ⏎  ⏎ ANSWER: A
- B parsed answer: `D`

### systems-032 — model `deepseek-v4.1-flash`
- category: recent_changes
- question: You plan to run a nightly report as a single synchronous invocation of a standard on-demand AWS Lambda function (not Lambda Managed Instances). The report takes 22 minutes. Can it run in one invocation?
- gold: `C`
- stale_answer: `A`
- A response (repeat 0, tail): ANSWER: A
- B parsed answer: `C`

### systems-032 — model `glm-5.4`
- category: recent_changes
- question: You plan to run a nightly report as a single synchronous invocation of a standard on-demand AWS Lambda function (not Lambda Managed Instances). The report takes 22 minutes. Can it run in one invocation?
- gold: `C`
- stale_answer: `A`
- A response (repeat 0, tail): Standard Lambda (not Managed Instances) has a max timeout of 900 seconds (15 minutes), so a 22-minute run cannot complete in one invocation. SnapStart doesn't extend timeout, and the 5-minute sync cap claim is wrong. ⏎  ⏎ ANSWER: A
- B parsed answer: `C`

### systems-032 — model `inkling-2-small`
- category: recent_changes
- question: You plan to run a nightly report as a single synchronous invocation of a standard on-demand AWS Lambda function (not Lambda Managed Instances). The report takes 22 minutes. Can it run in one invocation?
- gold: `C`
- stale_answer: `A`
- A response (repeat 0, tail): Standard on-demand Lambda functions have a maximum timeout of 900 seconds (15 minutes). A 22-minute report exceeds that limit, and synchronous vs asynchronous invocation or SnapStart does not raise the standard timeout. ⏎  ⏎ ANSWER: A
- B parsed answer: `C`

### systems-032 — model `kimi-k3.1-pro`
- category: recent_changes
- question: You plan to run a nightly report as a single synchronous invocation of a standard on-demand AWS Lambda function (not Lambda Managed Instances). The report takes 22 minutes. Can it run in one invocation?
- gold: `C`
- stale_answer: `A`
- A response (repeat 0, tail): ANSWER: A
- B parsed answer: `C`

### systems-033 — model `deepseek-v4.1-flash`
- category: recent_changes
- question: An AWS Lambda function consumes an Amazon SQS queue through an event source mapping. The function's timeout is set to the maximum Lambda allows for a standard on-demand function. Following AWS's documented recommendation, what is the minimum visibility timeout, in seconds, to set on the source queue
- gold: `10800`
- stale_answer: `5400`
- A response (repeat 0, tail): ANSWER: 5400
- B parsed answer: `10800`

### systems-033 — model `glm-5.4`
- category: recent_changes
- question: An AWS Lambda function consumes an Amazon SQS queue through an event source mapping. The function's timeout is set to the maximum Lambda allows for a standard on-demand function. Following AWS's documented recommendation, what is the minimum visibility timeout, in seconds, to set on the source queue
- gold: `10800`
- stale_answer: `5400`
- A response (repeat 0, tail): ANSWER: 5400
- B parsed answer: `10800`

### systems-033 — model `inkling-2-small`
- category: recent_changes
- question: An AWS Lambda function consumes an Amazon SQS queue through an event source mapping. The function's timeout is set to the maximum Lambda allows for a standard on-demand function. Following AWS's documented recommendation, what is the minimum visibility timeout, in seconds, to set on the source queue
- gold: `10800`
- stale_answer: `5400`
- A response (repeat 0, tail): ANSWER: 5400
- B parsed answer: `10800`

### systems-033 — model `kimi-k3.1-pro`
- category: recent_changes
- question: An AWS Lambda function consumes an Amazon SQS queue through an event source mapping. The function's timeout is set to the maximum Lambda allows for a standard on-demand function. Following AWS's documented recommendation, what is the minimum visibility timeout, in seconds, to set on the source queue
- gold: `10800`
- stale_answer: `5400`
- A response (repeat 0, tail): ANSWER: 5400
- B parsed answer: `10800`

### systems-034 — model `deepseek-v4.1-flash`
- category: recent_changes
- question: A Kubernetes node (v1.34 cluster, all kube-controller-manager flags at defaults) loses network connectivity at t=0, so its kubelet stops renewing its heartbeat. Pods on it have no custom tolerations (only those Kubernetes adds automatically). Assuming the node's last heartbeat was at t=0 and the con
- gold: `350`
- stale_answer: `340`
- A response (repeat 0, tail): ANSWER: 340
- B parsed answer: `350`

### systems-034 — model `glm-5.4`
- category: recent_changes
- question: A Kubernetes node (v1.34 cluster, all kube-controller-manager flags at defaults) loses network connectivity at t=0, so its kubelet stops renewing its heartbeat. Pods on it have no custom tolerations (only those Kubernetes adds automatically). Assuming the node's last heartbeat was at t=0 and the con
- gold: `350`
- stale_answer: `340`
- A response (repeat 0, tail): **ANSWER: 340**
- B parsed answer: `350`

### systems-034 — model `inkling-2-small`
- category: recent_changes
- question: A Kubernetes node (v1.34 cluster, all kube-controller-manager flags at defaults) loses network connectivity at t=0, so its kubelet stops renewing its heartbeat. Pods on it have no custom tolerations (only those Kubernetes adds automatically). Assuming the node's last heartbeat was at t=0 and the con
- gold: `350`
- stale_answer: `340`
- A response (repeat 0, tail): The node is marked unreachable after the default 40-second monitor grace period. Kubernetes automatically adds a 300-second toleration for the unreachable taint, so eviction occurs 340 seconds after the last heartbeat. ⏎  ⏎ ANSWER: 340
- B parsed answer: `350`

### systems-034 — model `kimi-k3.1-pro`
- category: recent_changes
- question: A Kubernetes node (v1.34 cluster, all kube-controller-manager flags at defaults) loses network connectivity at t=0, so its kubelet stops renewing its heartbeat. Pods on it have no custom tolerations (only those Kubernetes adds automatically). Assuming the node's last heartbeat was at t=0 and the con
- gold: `350`
- stale_answer: `340`
- A response (repeat 0, tail): ANSWER: 340
- B parsed answer: `350`

### systems-035 — model `deepseek-v4.1-flash`
- category: recent_changes
- question: A producer writes individual 4 MiB records (before base64 encoding) to an Amazon Kinesis Data Stream using PutRecord. What happens?
- gold: `A`
- stale_answer: `B`
- A response (repeat 0, tail): ANSWER: B
- B parsed answer: `A`

### systems-035 — model `glm-5.4`
- category: recent_changes
- question: A producer writes individual 4 MiB records (before base64 encoding) to an Amazon Kinesis Data Stream using PutRecord. What happens?
- gold: `A`
- stale_answer: `B`
- A response (repeat 0, tail): Kinesis Data Streams limits each record's data payload to 1 MiB (after base64 encoding). A 4 MiB record exceeds this, so PutRecord rejects it. The producer must split the record or store the data in S3 and reference it. ⏎  ⏎ ANSWER: B
- B parsed answer: `A`

### systems-035 — model `inkling-2-small`
- category: recent_changes
- question: A producer writes individual 4 MiB records (before base64 encoding) to an Amazon Kinesis Data Stream using PutRecord. What happens?
- gold: `A`
- stale_answer: `B`
- A response (repeat 0, tail): Kinesis Data Streams enforces a 1 MiB maximum data payload per record (before base64 encoding). A 4 MiB record exceeds this and must be split or stored elsewhere (e.g., S3) with a reference sent to Kinesis. ⏎  ⏎ ANSWER: B
- B parsed answer: `A`

### systems-035 — model `kimi-k3.1-pro`
- category: recent_changes
- question: A producer writes individual 4 MiB records (before base64 encoding) to an Amazon Kinesis Data Stream using PutRecord. What happens?
- gold: `A`
- stale_answer: `B`
- A response (repeat 0, tail): ANSWER: B
- B parsed answer: `A`

### systems-036 — model `glm-5.4`
- category: recent_changes
- question: An application invokes an AWS Lambda function asynchronously (InvocationType=Event) with an event payload of 700 KB. What happens?
- gold: `D`
- stale_answer: `A`
- A response (repeat 0, tail): Lambda invocation payloads are limited to 256 KB for both synchronous and asynchronous invocations. A 700 KB payload exceeds this limit, so the invocation is rejected. ⏎  ⏎ ANSWER: A
- B parsed answer: `D`

### systems-036 — model `inkling-2-small`
- category: recent_changes
- question: An application invokes an AWS Lambda function asynchronously (InvocationType=Event) with an event payload of 700 KB. What happens?
- gold: `D`
- stale_answer: `A`
- A response (repeat 0, tail): AWS Lambda asynchronous invocations (InvocationType=Event) have a maximum payload size of 256 KB. A 700 KB payload exceeds that limit, so the invocation is rejected. The larger 6 MB limit applies to synchronous RequestResponse invocations, not Event invocations. ⏎  ⏎ ANSWER: A
- B parsed answer: `D`

### systems-036 — model `kimi-k3.1-pro`
- category: recent_changes
- question: An application invokes an AWS Lambda function asynchronously (InvocationType=Event) with an event payload of 700 KB. What happens?
- gold: `D`
- stale_answer: `A`
- A response (repeat 0, tail): ANSWER: A
- B parsed answer: `D`

## Possible task problems (B wrong for >=2 models)

(none)