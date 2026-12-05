# coding results
## Suite `coding`

Records: 1260 (ok 1260, error 0, timeout 0)

| model | A (closed) | B (reference) | C (control) | B−A | C−A | repeat agreement |
|---|---|---|---|---|---|---|
| *random baseline* | 0.184 | 0.184 | 0.184 | — | — | — |
| deepseek-v4.1-flash | 0.838 [0.714,0.943] | 1.000 [1.000,1.000] | 0.810 [0.676,0.924] | 0.162 [0.057,0.286] | -0.029 [-0.076,0.010] | 0.933 |
| glm-5.4 | 0.714 [0.600,0.819] | 0.952 [0.895,0.990] | 0.695 [0.552,0.829] | 0.238 [0.133,0.362] | -0.019 [-0.133,0.086] | 0.743 |
| inkling-2-small | 0.781 [0.648,0.895] | 1.000 [1.000,1.000] | 0.714 [0.562,0.848] | 0.219 [0.105,0.352] | -0.067 [-0.133,-0.019] | 0.905 |
| kimi-k3.1-pro | 0.762 [0.619,0.876] | 0.990 [0.971,1.000] | 0.743 [0.600,0.857] | 0.229 [0.105,0.371] | -0.019 [-0.076,0.038] | 0.857 |
| **pooled** | 0.774 [0.660,0.867] | 0.986 [0.969,0.998] | 0.740 [0.605,0.857] | 0.212 [0.117,0.329] | -0.033 [-0.083,0.012] | 0.619 |

Answer outcomes (per model × condition):

| model | condition | correct | stale | other wrong | unparseable (truncated) | n |
|---|---|---|---|---|---|---|
| deepseek-v4.1-flash | A | 88 | 8 | 7 | 2 (2) | 105 |
| deepseek-v4.1-flash | B | 105 | 0 | 0 | 0 (0) | 105 |
| deepseek-v4.1-flash | C | 85 | 11 | 6 | 3 (3) | 105 |
| glm-5.4 | A | 75 | 17 | 11 | 2 (0) | 105 |
| glm-5.4 | B | 100 | 0 | 0 | 5 (0) | 105 |
| glm-5.4 | C | 73 | 19 | 11 | 2 (0) | 105 |
| inkling-2-small | A | 82 | 16 | 7 | 0 (0) | 105 |
| inkling-2-small | B | 105 | 0 | 0 | 0 (0) | 105 |
| inkling-2-small | C | 75 | 16 | 14 | 0 (0) | 105 |
| kimi-k3.1-pro | A | 80 | 15 | 10 | 0 (0) | 105 |
| kimi-k3.1-pro | B | 104 | 0 | 1 | 0 (0) | 105 |
| kimi-k3.1-pro | C | 78 | 19 | 8 | 0 (0) | 105 |

Per-category B−A gap:

| category | n tasks | deepseek-v4.1-flash | glm-5.4 | inkling-2-small | kimi-k3.1-pro | pooled |
|---|---|---|---|---|---|---|
| dataframe_defaults | 8 | 0.458 | 0.292 | 0.375 | 0.292 | 0.354 |
| deprecation_removal | 6 | 0.111 | 0.222 | 0.278 | 0.444 | 0.264 |
| framework_migration | 7 | 0.048 | 0.143 | 0.143 | 0.095 | 0.107 |
| numeric_array_semantics | 5 | 0.000 | 0.267 | 0.067 | 0.000 | 0.083 |
| runtime_semantics | 9 | 0.111 | 0.259 | 0.185 | 0.259 | 0.204 |

Stale-rate (stale answers / wrong parseable answers):

| model | A | B | C |
|---|---|---|---|
| deepseek-v4.1-flash | 8/15 (0.53) | 0/0 (—) | 11/17 (0.65) |
| glm-5.4 | 17/28 (0.61) | 0/0 (—) | 19/30 (0.63) |
| inkling-2-small | 16/23 (0.70) | 0/0 (—) | 16/30 (0.53) |
| kimi-k3.1-pro | 15/25 (0.60) | 0/1 (0.00) | 19/27 (0.70) |
