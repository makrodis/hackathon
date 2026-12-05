# VersionShift: does the model know which version its code runs on?

## What it measures

Engineers keep asking one question during upgrades, code review and debugging:
*what does this snippet do on the version we pin?* VersionShift asks a model that
question. Each of its 35 tasks has three parts:

- a short Python snippet of 12 lines or fewer;
- a pinned runtime or library version, e.g. "CPython 3.15", "pandas 3.1", "SQLAlchemy 2.1";
- a request for a strictly formatted answer: the printed line, a dtype, a number, an
  exception class, or one letter for an outcome.

Every snippet is trivial to trace once you know the rule. A wrong answer therefore
points to **missing version-specific knowledge**, not weak reasoning. Typically the
model applies the semantics of the older, much more common version in its training
data, or it has never seen a 2025-2026 release.

Every task also records a `stale_answer`. This is what the same snippet produced on the
previous version, and it was obtained by running the snippet there. The grader can then
split wrong answers into two groups:

- **stale**: the model gave the old behaviour correctly;
- **other**: anything else.

Snapshot date: 2026-12-05. On that date the latest releases were CPython 3.15.2,
NumPy 2.5.5, pandas 3.1.2, Pydantic 2.14.4 and SQLAlchemy 2.1.10.

## Why existing evals in this track miss it

- **MaxxBench** asks what happens when memory stops helping, using mutated algorithm
  puzzles. Those tasks are mostly reasoning, and the right answer does not depend on a
  version.
- **ImpossibleBench and FrontierCode** measure agent behaviour on repositories:
  test-versus-spec conflicts, finding sibling bugs, and honest reporting. They do not
  isolate whether the model knows how the pinned dependency behaves.
- **Version-aware code benchmarks** such as VersiCode and GitChameleon exist. They are
  built mostly from library histories up to 2023-2024, and they score code generation,
  so a failure there can come from reasoning as well as from knowledge.
- **VersionShift differs** in two ways. It targets 2024-2026 breaking changes, including
  releases from after most training cutoffs (Python 3.15, pandas 3.1, NumPy 2.5,
  SQLAlchemy 2.1). It also keeps reasoning near zero. The A/B/C design checks the
  knowledge reading directly: condition B adds a ~100-word changelog paraphrase, and
  condition C adds an unrelated passage of the same length.

## Knowledge categories (35 tasks)

| category | n | what changed | example task |
|---|---|---|---|
| `runtime_semantics` | 9 | CPython 3.13-3.15 language/runtime semantics: PEP 667 `locals()`, docstring dedent, PEP 649 deferred annotations, PEP 758, PEP 765, tarfile `data` filter default, PEP 810 lazy imports, PEP 814 `frozendict`, PEP 686 UTF-8 default | coding-006: under 3.15, `lazy import missing_pkg; print("startup ok")` followed by a later use: what is printed? (gold: "startup ok", then ModuleNotFoundError at first use; stale: SyntaxError) |
| `numeric_array_semantics` | 5 | NumPy 2 NEP 50 promotion, NEP 51 scalar repr, `copy=False` semantics | coding-013: `np.array([1.0], dtype=np.float16) + 1e5` on NumPy 2.4 prints `[inf]` (stale: `[100001.]`) |
| `dataframe_defaults` | 8 | pandas 3.0 `str` dtype, Copy-on-Write, removed `H` alias, µs resolution, calendar-day `Day`; pandas 3.1 categorical inference and numeric-input resolution | coding-021: `read_csv(..., dtype="category")` on ZIP codes under pandas 3.1 gives categories `[2134, 10001]` (stale: `['02134', '10001']`) |
| `framework_migration` | 7 | Pydantic v2 coercion, required `Optional`, removed config keys, compact JSON; SQLAlchemy 2.0 strict `execute()`, no autocommit; SQLAlchemy 2.1 psycopg 3 default driver | coding-028: insert without `commit()` on SQLAlchemy 2.0, then count rows gives 0 (stale: 1) |
| `deprecation_removal` | 6 | the release where a deprecation turns into an error: legacy `ast` visitors (3.14), `int()`/`__trunc__` (3.14), `asyncio.get_event_loop()` (3.14), `strptime` `%d` without year (3.15), `np.trapz` (2.4), 2-D `np.cross` (2.5) | coding-033: `datetime.strptime("03-15", "%m-%d")` on 3.15 raises ValueError (stale: prints `1900 3 15` with a DeprecationWarning) |

Answer types: 18 choice, 13 exact, 4 number. Choice options were rotated so the correct
letters are balanced: A=5, B=5, C=4, D=4.

## How answers were sourced and verified

1. **Execution ground truth.** `tools/build_tasks.py --run` runs every snippet twice
   and writes the observed stdout, uncaught exception and warnings into `notes`:
   - under the pinned environment;
   - under a contrast environment with the old behaviour.

   Exact pins: CPython 3.12.9 / 3.13.12 / 3.14.7 (Homebrew) and 3.15.2 (uv-managed);
   libraries installed with `uv run --no-project --with`, i.e. numpy 1.26.4 / 2.3.5 /
   2.4.6 / 2.5.5, pandas 2.2.3 / 3.0.6 / 3.1.2, pydantic 1.10.27 / 2.14.4, sqlalchemy
   1.4.54 / 2.0.59 / 2.1.10. Every gold matched the pinned run. Every
   `stale_answer` matched the contrast run except coding-008, whose stale behaviour is Windows-only.
2. **Document ground truth.** Each task cites the official What's New page, NEP,
   release notes or migration guide (`source_url`, listed in `SOURCES.md`). Every page
   was fetched and checked.
3. **Independent verification.** A fresh `claude -p` session received only the
   question, the choices and `source_url`, with WebFetch enabled and no gold. It
   re-derived every answer. The first pass answered 18 items from memory, so those 18
   were re-run with a mandatory fetch of the source. Final agreement: **35/35**
   (`verification.jsonl`). Two items were edited after verification:
   - coding-027: a distractor was replaced and the item re-verified, because
     ObjectNotExecutableError subclasses ArgumentError and the old "ArgumentError"
     option was partly true.
   - All choice items: options were rotated. The verifier's chosen option *text* was
     remapped to its new letter.
4. **Leak check.** `python -m eval.validate --suite coding` reports 0 errors. No gold or
   correct option text appears in any reference passage. The passages state the rule,
   and the model still has to apply it to the snippet. All passages are 80-220 words,
   and B/C length ratios are within 1.5.

## Known limitations

- **Hard to execute everywhere.** coding-008 (UTF-8 default) depends on a Windows code
  page and could not be run on the macOS build host. Its gold rests on PEP 686 and
  What's New 3.15, backed by a host run showing UTF-8 mode is on by default in 3.15.
  coding-032 is graded for Linux; its loop class name appears only in the stale answer.
- **Some exception names come from execution, not the page.** For coding-010, 017,
  020, 027 and 035 the source states the rule but not the exception class. The class
  comes from execution, and the verifier inferred it correctly.
- **One verifier family.** All verification used one Claude model, and it showed strong
  knowledge even of 3.15 and pandas 3.1. This is a single check, not a panel.
- **A Python snapshot.** Patch releases can change behaviour. Pins are recorded so that
  re-running `build_tasks.py --run` detects drift.
- **Correlated items.** coding-015 and coding-020 both depend on the pandas 3.0 `str`
  dtype. coding-010, 012 and 013 all depend on NEP 50. Per-category gaps should be read
  with that in mind.
