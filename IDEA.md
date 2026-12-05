# IDEA: VersionShift — does the model know which version of the world its code runs in?

## Chosen idea
**VersionShift: version-pinned code behavior after breaking changes.** Real engineers constantly ask
"what does this snippet do *on the version we pin*?" during upgrades, reviews and debugging. Each task
gives a short Python snippet plus a pinned runtime/library version (e.g. "Python 3.14", "NumPy 2.1",
"pandas 3.0", "Pydantic 2.x", "SQLAlchemy 2.0") and asks for a strictly formatted answer: the exact
printed output, the resulting dtype/type name, a letter choice among outcomes (A runs / B warns /
C raises <X>), or which line fails. Every answer is grounded in an official changelog, "What's New",
migration guide, NEP or PEP. Models are smart enough to trace the code; they fail because they apply
*stale* semantics memorized from the older, far more common version in training data (or never saw
post-cutoff 2025-26 releases). Condition B adds the ~150-word changelog/migration excerpt describing
the rule (never the snippet's answer); condition C adds an unrelated changelog excerpt of similar
length. This directly answers the Coding track's MaxxBench-style question ("what happens when memory
stops helping?") and "what passing should mean in a real codebase": code that is right for 2023 is a
silent bug in 2026. The output tells model builders exactly which release notes their training data
is missing.

## Knowledge categories (report gap per category)
1. **Language-runtime semantic changes** (CPython 3.12/3.13/3.14: PEP 667 `locals()`, PEP 765 `return` in
   `finally`, PEP 649/749 deferred annotations, removed stdlib modules per PEP 594).
2. **Numeric/type-promotion rule changes** (NumPy 2 NEP 50 scalar promotion, repr changes, removed aliases).
3. **Data-library default changes** (pandas 3.0 default `str` dtype, Copy-on-Write making chained
   assignment a no-op, changed frequency aliases "H"->"h", "M"->"ME").
4. **Framework major-version API migrations** (Pydantic v1->v2 `.dict()`->`.model_dump()`, validators;
   SQLAlchemy 2.0 `select()`/autocommit removal).
5. **Deprecation-to-removal timelines** (which version first warns vs. raises; e.g. `datetime.utcnow()`
   deprecated in 3.12, `distutils` gone in 3.12, `imp` gone in 3.12, `asyncio.get_event_loop()` behavior).

## Example task sketches
1. *NumPy 2.x:* `x = np.float32(3) + 3.0; print(x.dtype)` -> answer `float32` (NumPy 1.x gave
   `float64`). Source: NEP 50 "Promotion rules for Python scalars" + NumPy 2.0 migration guide
   (numpy.org/neps/nep-0050-scalar-promotion.html).
2. *pandas 3.0:* `s = pd.Series(["a","b"]); print(s.dtype)` and a chained-assignment snippet
   `df["a"][0] = 99; print(df.loc[0,"a"])` -> answers `str` and the *unchanged* original value.
   Source: pandas 3.0.0 "What's new" (pandas.pydata.org/docs/whatsnew/v3.0.0.html), Copy-on-Write guide.
3. *Python 3.14:* function with `return` inside `finally` compiled under 3.14 -> letter choice
   "B: emits SyntaxWarning at compile time". Source: PEP 765 and "What's New In Python 3.14"
   (docs.python.org/3/whatsnew/3.14.html). (Alt: `locals()` snapshot semantics in 3.13, PEP 667.)

Grading: exact-match after normalization (strip whitespace/case for letters; exact token for
dtypes/outputs). Every item is verifiable by actually running the snippet in a pinned `uv` env, so
answers are doubly grounded (doc + execution) and experts cannot disagree.

## Scoring table (1-5; Imp=importance, Nov=novelty, Thesis=thesis fit, Grade=objective gradability, Feas=2h feasibility, Track=sponsor fit)
| # | Candidate | Imp | Nov | Thesis | Grade | Feas | Track | Total | Notes |
|---|-----------|-----|-----|--------|-------|------|-------|-------|-------|
| 1 | **VersionShift: version-pinned behavior after breaking changes** | 5 | 4 | 5 | 5 | 5 | 5 | **29** | Chosen. Runnable ground truth + official changelogs. |
| 2 | Spec-exact standards edge cases in code (SemVer precedence, RFC 3339 vs ISO 8601, WHATWG URL parsing, TOML 1.0, JSON Schema 2020-12) | 4 | 4 | 5 | 5 | 4 | 4 | **26** | Runner-up. |
| 3 | Config/CI syntax by version (GitHub Actions expressions, Dockerfile, Kubernetes API removals e.g. 1.25 PSP, deprecated apiVersions) | 4 | 4 | 5 | 4 | 4 | 4 | 25 | Good but K8s answers drift; harder to execute locally. |
| 4 | Secure-defaults knowledge (which crypto/TLS/hash params current OWASP/NIST SP 800-63B/800-132 require) | 5 | 3 | 4 | 4 | 4 | 3 | 23 | Less "coding behavior"; partly well-covered by security evals. |
| 5 | Package-manager resolution rules (pip/uv/npm semver ranges, `^0.x` caret semantics, PEP 440 pre-release matching) | 4 | 4 | 4 | 5 | 4 | 4 | 25 | Strong; could merge into #2 as a category. |
| 6 | SQL dialect differences (Postgres vs MySQL vs SQLite: NULL ordering, integer division, string comparison collation) | 4 | 3 | 4 | 5 | 4 | 3 | 23 | Somewhat known; mixes reasoning. |
| 7 | ImpossibleBench-style test-vs-spec conflict flagging | 4 | 2 | 1 | 3 | 2 | 5 | 17 | Rejected: existing benchmark, agentic, behavior not knowledge. |
| 8 | Sibling-bug thoroughness (FrontierCode-style) | 4 | 2 | 1 | 3 | 2 | 5 | 17 | Rejected: existing, needs repos/agents, not knowledge gap. |
| 9 | Overclaim/honesty in agent reports | 4 | 2 | 1 | 3 | 2 | 4 | 16 | Rejected: needs agent transcripts; not knowledge. |
| 10 | Algorithm puzzles with mutated requirements (MaxxBench-style) | 3 | 2 | 2 | 4 | 3 | 4 | 18 | Rejected: mainly reasoning; MaxxBench exists. |
| 11 | GPU kernel/hardware-specific perf facts (CUDA compute-capability limits, PTX ISA) | 3 | 4 | 5 | 4 | 3 | 3 | 22 | Niche; harder to keep strong-model closed-book in 0-90% band reliably. |

## Rationale
Coding models can trace a 5-line snippet, so wrong answers on VersionShift isolate missing,
version-specific knowledge rather than reasoning failure, and the A-vs-B gap (with C as control)
proves it. Every item is grounded twice: in an official changelog/PEP/NEP and by executing it under
the pinned version, giving an unimpeachable code-graded answer key. It speaks directly to Cognition's
track question of what "passing" means in a real codebase (stale-API code silently breaks on
upgrade) and yields an actionable per-category map of which release notes builders should add.

## Runner-up
**SpecEdge: standards-exact edge cases in code** — SemVer 2.0.0 precedence, PEP 440 version
ordering, RFC 3339/ISO 8601 timestamp validity, WHATWG URL parsing, TOML 1.0 / JSON Schema
2020-12 corner cases; answers are exact tokens/orderings citable to the spec text.
