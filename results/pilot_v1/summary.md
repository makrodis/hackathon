# EVAL RESULTS

## Suite `open`

Records: 120 (ok 120, error 0, timeout 0)

| model | A (closed) | B (reference) | C (control) | B−A | C−A | unparseable | truncated | repeat agreement |
|---|---|---|---|---|---|---|---|---|
| *random baseline* | 0.057 | 0.057 | 0.057 | — | — | — | — | — |
| deepseek-v4.1-flash | 0.200 [0.000,0.500] | 1.000 [1.000,1.000] | 0.200 [0.000,0.500] | 0.800 | 0.000 | 10 | 10 | 0.200 |
| glm-5.4 | 0.100 [0.000,0.300] | 0.800 [0.600,1.000] | 0.000 [0.000,0.000] | 0.700 | -0.100 | 3 | 0 | 0.200 |
| inkling-2-small | 0.500 [0.200,0.800] | 1.000 [1.000,1.000] | 0.400 [0.100,0.700] | 0.500 | -0.100 | 0 | 0 | 0.400 |
| kimi-k3.1-pro | 0.500 [0.200,0.800] | 1.000 [1.000,1.000] | 0.300 [0.000,0.600] | 0.500 | -0.200 | 0 | 0 | 0.300 |

Per-category B−A gap:

| category | deepseek-v4.1-flash | glm-5.4 | inkling-2-small | kimi-k3.1-pro |
|---|---|---|---|---|
| federal_tax | 0.6667 | 0.6667 | 0.3333 | 0.3333 |
| medical_coding | 1.0 | 0.0 | 0.5 | 0.5 |
| social_insurance | 0.75 | 1.0 | 0.5 | 0.5 |
| state_labor | 1.0 | 1.0 | 1.0 | 1.0 |

Stale-rate (stale answers / wrong parseable answers):

| model | A | B | C |
|---|---|---|---|
| deepseek-v4.1-flash | 2/3 (0.67) | 0/0 (—) | 3/3 (1.00) |
| glm-5.4 | 4/9 (0.44) | 0/0 (—) | 5/9 (0.56) |
| inkling-2-small | 0/5 (0.00) | 0/0 (—) | 3/6 (0.50) |
| kimi-k3.1-pro | 1/5 (0.20) | 0/0 (—) | 3/7 (0.43) |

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
