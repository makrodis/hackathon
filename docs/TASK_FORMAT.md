# Task format and authoring rules (all suites)

Each suite lives in `suites/<suite>/` and owns: `IDEA.md`, `tasks.jsonl`, `control_pool.jsonl`,
`SOURCES.md`, `verification.jsonl`, `README_SECTION.md`. The shared harness (`eval/`, `run_all.sh`)
runs every task in three conditions:

- **A closed-book**: question only.
- **B knowledge-provided**: question + `reference_passage` (shown under the heading "Reference notes:").
- **C control**: question + `control_passage` (same heading), an unrelated passage of similar length.

## tasks.jsonl (one JSON object per line)

| field | type | notes |
|---|---|---|
| `id` | str | `<suite>-NNN`, stable |
| `category` | str | knowledge type, one of the suite's 3-5 categories (used for the per-category gap table) |
| `question` | str | self-contained work scenario; no hint that it is a test; states every assumption needed |
| `answer_type` | `choice` \| `number` \| `exact` \| `set` | |
| `choices` | list[str] | only for `choice`; 4-5 options, texts only (labels A,B,C... added by harness) |
| `gold` | str \| number \| list | `choice`: the letter ("B"); `number`: a number; `exact`: list of acceptable spellings; `set`: list of items (order-free) |
| `tolerance` | number | optional, absolute, `number` only |
| `stale_answer` | same as gold | optional: the pre-change / commonly memorised wrong answer (scored as "stale" if given) |
| `reference_passage` | str | 80-220 words, own words, states the rule/fact/procedure; MUST NOT contain the final answer verbatim; the model must still apply it (compute a date, map a rule onto the scenario, pick the option) |
| `control_passage` | str | optional; else harness picks from `control_pool.jsonl` by length. Same register (technical/regulatory prose) but unrelated topic |
| `source_url` | str | public, official (spec, changelog, statute, regulator, vendor doc) |
| `source_title` | str | |
| `source_excerpt_summary` | str | one line: where on the page the fact is |
| `verified` | bool | true only after independent verification agreed |
| `notes` | str | ambiguity notes, assumptions |

`control_pool.jsonl`: `{"id","text"}` per line, 8+ passages, 80-220 words, technical prose on unrelated topics.

## Rules
1. Every gold answer traceable to `source_url`. No source -> drop the task.
2. Answer format strict and short. Letters for choice; plain numbers without units; exact tokens.
3. Leak rule: if the answer can be copied from the passage, rewrite the passage (give the rule, not the result). For choice tasks the passage must not restate the correct option.
4. No guessable tasks: distractors must be plausible (include the stale/common-memory answer as a distractor).
5. Independent verification: a separate subagent re-derives every gold from the source without seeing the author's answer; record `{"id","verifier_answer","agrees","comment"}` in `verification.jsonl`. Disagreement -> fix or drop.
6. Difficulty target: closed-book 0-90% for every model; B clearly above A.
7. Reference passages are short paraphrases with a citation, never long copied text.
