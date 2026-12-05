# systems results
## Suite `systems`

Records: 120 (ok 120, error 0, timeout 0)

| model | A (closed) | B (reference) | C (control) | B−A | C−A | unparseable | truncated | repeat agreement |
|---|---|---|---|---|---|---|---|---|
| *random baseline* | 0.149 | 0.149 | 0.149 | — | — | — | — | — |
| deepseek-v4.1-flash | 0.700 [0.400,1.000] | 1.000 [1.000,1.000] | 0.800 [0.600,1.000] | 0.300 | 0.100 | 2 | 2 | 0.700 |
| glm-5.4 | 0.800 [0.500,1.000] | 1.000 [1.000,1.000] | 0.700 [0.400,1.000] | 0.200 | -0.100 | 0 | 0 | 0.700 |
| inkling-2-small | 0.800 [0.500,1.000] | 1.000 [1.000,1.000] | 0.800 [0.500,1.000] | 0.200 | 0.000 | 0 | 0 | 0.800 |
| kimi-k3.1-pro | 0.800 [0.500,1.000] | 1.000 [1.000,1.000] | 0.700 [0.400,1.000] | 0.200 | -0.100 | 0 | 0 | 0.700 |

Per-category B−A gap:

| category | deepseek-v4.1-flash | glm-5.4 | inkling-2-small | kimi-k3.1-pro |
|---|---|---|---|---|
| autoscaling | 0.2857 | 0.2857 | 0.2857 | 0.2857 |
| quotas_limits | 0.3333 | 0.0 | 0.0 | 0.0 |

Stale-rate (stale answers / wrong parseable answers):

| model | A | B | C |
|---|---|---|---|
| deepseek-v4.1-flash | 1/2 (0.50) | 0/0 (—) | 1/1 (1.00) |
| glm-5.4 | 1/2 (0.50) | 0/0 (—) | 1/3 (0.33) |
| inkling-2-small | 1/2 (0.50) | 0/0 (—) | 1/2 (0.50) |
| kimi-k3.1-pro | 0/2 (0.00) | 0/0 (—) | 0/3 (0.00) |
