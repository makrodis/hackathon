# Design decisions

Format: what, who decided, why, trade-off.

| # | Time (ET) | Decision | Who | Why | Trade-off |
|---|---|---|---|---|---|
| D1 | 15:05 | One repo, three suites (coding, systems, open), one shared A/B/C harness | User (one repo, 2-3 tracks); Devin (which tracks) | Submission form takes one repo per team with multiple track tags; a shared harness makes results comparable across suites | Less depth than one big suite |
| D2 | 15:05 | Tracks chosen: Coding (VersionShift), Systems (SLO-Knobs), Open (RuleShift) | Devin | Highest scores in Step 0 research and the most objective ground truth: executable snippets, official limit docs, official 2026 figures. ConsumerRights dropped (overlaps RuleShift); Voice/Design/Revenue/Marketing fit text-only knowledge tasks less well or need live data | Voice (ElevenLabs) and Marketing (Profound) sponsor prizes not targeted |
| D3 | 15:06 | Three conditions: A closed-book, B reference passage (rule, not answer), C unrelated passage under the same "Reference notes:" label | User spec | Separates missing knowledge from reasoning and from "more context" effects | Passage quality matters; leak check in validate.py |
| D4 | 15:08 | Models: Modal Model APIs, Kimi K3.1 Pro (strong), DeepSeek V4.1 Flash (mid), GLM 5.3 Flash (weak) | Devin | Hosted on Modal (sponsor), pay-per-token, OpenAI-compatible; spans strong to small | Exact versions recorded from API response at run time |
| D5 | 15:08 | Fixed settings: temperature 0.7, top_p 1, max_tokens 4096, timeout 120 s, 2 repeats; cluster bootstrap 95% CIs by task | Devin | Repeats at T>0 give run-to-run variance; bootstrap CIs over tasks for uncertainty; 4096 tokens leaves room for reasoning models | Non-zero temperature adds noise; mitigated by repeats |
| D6 | 15:08 | Local OpenAI-compatible runner instead of Valkyrie | Devin | Valkyrie targets agent sandboxes and keys aren't ready; local runner with stable task format, Valkyrie export stub | Judges' "re-run on hosted platform" requires the export later |
| D7 | 15:09 | Strict `ANSWER: <x>` last line; unparseable = wrong and reported; errors/timeouts excluded and reported separately; truncation (finish_reason=length) reported | User spec | Code-gradable, no LLM judge needed | Format failures penalize models that ignore instructions; reported separately so readers can see it |
| D8 | 15:09 | `stale_answer` field: wrong answers matching the pre-change value scored as "stale" | Devin (from Open research) | Tells model builders whether the gap is outdated vs missing knowledge | Only defined for changed-rule tasks |
| D9 | 15:10 | Every gold verified by an independent subagent that sees the source but not the author's answer; coding golds also executed under pinned versions | User spec + Devin | Ground-truth trust | Fewer tasks in the time available |
