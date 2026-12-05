# Frontier AI Evals Hackathon (Cornell, 2026-12-05)

**The entry is [`knowledge-gap-evals/`](knowledge-gap-evals/).** Start with its [README](knowledge-gap-evals/README.md).

Four open-weight models score 63.5% closed-book on 105 code-graded work tasks, 98.4% when given a short passage stating the rule, and 62.5% with an unrelated passage. They fail for lack of knowledge, not reasoning. The tasks are in three suites, each for one track: Coding (VersionShift), Systems (SLO-Knobs) and Open (RuleShift).

```sh
cd knowledge-gap-evals && ./run_all.sh --dry-run   # no keys needed; see README for the real run
```

The other folders are reference material, not part of the entry:
- `*-eval/` folders: the first-pass idea research for each track (also copied to `knowledge-gap-evals/ideas/`).
- `.frontier_shared/`: the agent briefs and the original harness template.
