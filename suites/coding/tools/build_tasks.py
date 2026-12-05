"""Build suites/coding/tasks.jsonl (VersionShift) and re-execute every snippet.

Each task is a short Python snippet run under a pinned interpreter / library
version. With --run, every snippet is executed under the pinned environment
(and under a "contrast" environment holding the older behaviour) and the
observed output is written into the task's `notes`, so the answer key is
grounded twice: by the cited changelog and by execution.

    python suites/coding/tools/build_tasks.py --run      # execute + write
    python suites/coding/tools/build_tasks.py            # reuse cached runs

Interpreters used for the recorded runs (macOS arm64):
  CPython 3.12.9 / 3.13.12 / 3.14.7 (Homebrew), CPython 3.15.2 (uv-managed).
Library versions are installed on the fly by `uv run --no-project --with`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE = HERE.parent
CACHE = HERE / "observed_runs.json"
UV = os.environ.get("UV", str(Path.home() / ".local/bin/uv"))

PY = {
    "3.12": "/opt/homebrew/bin/python3.12",
    "3.13": "/opt/homebrew/bin/python3.13",
    "3.14": "/opt/homebrew/bin/python3.14",
    "3.15": str(Path.home() / ".local/share/uv/python/cpython-3.15-macos-aarch64-none/bin/python3.15"),
}
PY_FULL = {"3.12": "3.12.9", "3.13": "3.13.12", "3.14": "3.14.7", "3.15": "3.15.2"}

RUN_TAIL = ("If the script stops with an uncaught exception, answer with the "
            "exception class name only (no module prefix).")


def env_label(env):
    py, pkgs = env
    s = f"CPython {PY_FULL[py]}"
    if pkgs:
        s += " + " + ", ".join(pkgs)
    return s


def q(scenario, code, ask):
    return f"{scenario}\n\n```python\n{code.strip()}\n```\n\n{ask}"


# --------------------------------------------------------------------------
# Task definitions. `env` = pinned environment, `contrast` = older behaviour.
# --------------------------------------------------------------------------
T = []

# ===================== runtime_semantics (CPython) =========================
T.append(dict(
    category="runtime_semantics",
    env=("3.13", []), contrast=("3.12", []),
    code='''
def f():
    x = 1
    a = locals()
    x = 2
    b = locals()
    print(a is b, a['x'])

f()
''',
    scenario="A debugging helper in our service captures `locals()` inside a function. Production runs CPython 3.13 and the file is executed as a normal script.",
    ask="What exactly does the script print? Answer with the printed line only.",
    answer_type="exact", gold=["False 1"], stale_answer=["True 2"],
    reference_passage=(
        "PEP 667, implemented in CPython 3.13, gave locals() defined semantics in optimized scopes "
        "(function bodies, generators, coroutines and comprehensions). In those scopes every call to "
        "locals() now constructs and returns a brand-new dictionary holding a snapshot of the local "
        "variable bindings at the moment of the call. Snapshots are independent of each other and of "
        "the frame: rebinding a local variable afterwards does not alter a dictionary that was already "
        "returned, and two calls never hand back the same object. Before 3.13, CPython kept a single "
        "cached dictionary per frame, and each locals() call refreshed that cached dictionary in place and "
        "returned it again, so earlier references observed later updates. Module-level and class-body "
        "scopes are unaffected: there locals() still returns the real namespace mapping. "
        "(What's New in Python 3.13, 'Defined mutation semantics for locals()'.)"),
    source_url="https://docs.python.org/3/whatsnew/3.13.html",
    source_title="What's New In Python 3.13 (PEP 667: defined mutation semantics for locals())",
    source_excerpt_summary="Summary bullet 'PEP 667' and the porting note 'Calling locals() in an optimized scope now produces an independent snapshot on each call'.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.14", []), contrast=("3.13", []),
    code='''
class Order:
    total: Money = 0

print(Order.total)
''',
    scenario="A model module was copied from another service; the name `Money` is not defined or imported anywhere in this file. The module is run as a script on CPython 3.14 (no `from __future__` imports).",
    ask="What happens when the script runs?",
    answer_type="choice",
    choices=[
        "It prints 0",
        "It raises NameError while the class body executes, because Money is undefined",
        "It prints 0 but first emits a SyntaxWarning about the undefined annotation name",
        "It raises TypeError because the annotation is not a type",
    ],
    gold="A", stale_answer="B",
    reference_passage=(
        "PEP 649 and PEP 749, shipped in CPython 3.14, change when annotations are evaluated. "
        "Annotations on functions, classes and modules are no longer evaluated eagerly when the "
        "definition executes. Instead the compiler stores them in a special annotate function, and the "
        "expressions are evaluated only on demand, for example when code reads __annotations__ or calls "
        "annotationlib.get_annotations(). Consequently a forward reference or an otherwise undefined "
        "name inside an annotation no longer needs to be quoted, and it only causes an error if and when "
        "the annotations are actually evaluated in the VALUE format; the FORWARDREF and STRING formats "
        "can introspect them without failing. Assignments that accompany an annotation still execute "
        "normally. Code using 'from __future__ import annotations' keeps the older stringified behaviour. "
        "(What's New in Python 3.14, 'Deferred evaluation of annotations'.)"),
    source_url="https://docs.python.org/3/whatsnew/3.14.html",
    source_title="What's New in Python 3.14 (PEP 649 & PEP 749: Deferred evaluation of annotations)",
    source_excerpt_summary="New features > 'PEP 649 & PEP 749: Deferred evaluation of annotations', first two paragraphs and the annotationlib example.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.14", []), contrast=("3.13", []),
    code='''
try:
    int("x")
except ValueError, TypeError:
    print("caught")
''',
    scenario="A teammate wrote this handler in a service that runs on CPython 3.14. The file is executed as a script.",
    ask="Which statement describes what happens?",
    answer_type="choice",
    choices=[
        "Compilation fails with SyntaxError: multiple exception types must be parenthesized",
        "It prints caught; the clause handles both ValueError and TypeError",
        "It prints caught; the clause handles only ValueError and binds the exception object to the name TypeError",
        "It emits a SyntaxWarning at compile time, then prints caught",
    ],
    gold="B", stale_answer="A",
    reference_passage=(
        "PEP 758, accepted for CPython 3.14, relaxes the grammar of exception handlers. An except or "
        "except* clause may now list several exception types separated by commas without wrapping them "
        "in parentheses, as long as the clause does not use an 'as' name. When 'as' is present, the "
        "parenthesized tuple form is still mandatory. The unparenthesized list means exactly the same "
        "thing as the equivalent parenthesized tuple of types. In earlier Python 3 releases the "
        "unparenthesized comma form was rejected by the parser, and the old Python 2 meaning of a comma "
        "(binding the caught exception to the second name) has not existed in Python 3 at all. "
        "(What's New in Python 3.14, 'PEP 758: Allow except and except* expressions without brackets'.)"),
    source_url="https://docs.python.org/3/whatsnew/3.14.html",
    source_title="What's New in Python 3.14 (PEP 758)",
    source_excerpt_summary="Other language changes > 'PEP 758: Allow except and except* expressions without brackets', with the TimeoutError, ConnectionRefusedError example.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.14", []), contrast=("3.13", []),
    code='''
def f():
    try:
        return 1
    finally:
        return 2

print(f())
''',
    scenario="A legacy helper is run as a script on CPython 3.14 with the default warning filters.",
    ask="Which statement describes what happens?",
    answer_type="choice",
    choices=[
        "It prints 2 with no warning",
        "Compilation fails with SyntaxError",
        "A SyntaxWarning is emitted when the file is compiled, then it prints 2",
        "A SyntaxWarning is emitted when the file is compiled, then it prints 1",
        "A RuntimeWarning is emitted when f() executes, then it prints 2",
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "PEP 765, implemented in CPython 3.14, targets control flow that silently escapes a finally "
        "block. The compiler now issues a SyntaxWarning whenever a return, break or continue statement "
        "would leave a finally block. The diagnostic is produced while the source is being compiled (for "
        "example when a script or module is first compiled to bytecode), not when the function is later "
        "called. Runtime semantics are deliberately unchanged in this release: such a statement still "
        "takes effect exactly as before, overriding whatever the try block was doing. Projects that find "
        "the diagnostic redundant can silence it with an ignore::SyntaxWarning filter, e.g. "
        "-Werror -Wignore::SyntaxWarning on the command line. "
        "(What's New in Python 3.14, 'PEP 765: Control flow in finally blocks'.)"),
    source_url="https://docs.python.org/3/whatsnew/3.14.html",
    source_title="What's New in Python 3.14 (PEP 765)",
    source_excerpt_summary="Other language changes > 'PEP 765: Control flow in finally blocks'.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.13", []), contrast=("3.12", []),
    code='''
def f():
    """
    Usage:
      run
    """

print(repr(f.__doc__))
''',
    scenario="Our CLI prints function docstrings as help text. The code runs on CPython 3.13 (docstrings are not stripped; no -OO).",
    ask="What does the script print?",
    answer_type="choice",
    choices=[
        "'\\n    Usage:\\n      run\\n    '",
        "'\\nUsage:\\n  run\\n'",
        "'Usage:\\n  run'",
        "'\\nUsage:\\nrun\\n'",
    ],
    gold="B", stale_answer="A",
    reference_passage=(
        "Starting with CPython 3.13 the compiler post-processes docstrings to shrink bytecode caches and "
        "memory use. When a docstring literal is compiled, the common leading indentation shared by its "
        "lines is removed from every line, in the same spirit as textwrap.dedent. Relative indentation "
        "beyond the common prefix is preserved, and lines that contain only whitespace end up empty. "
        "Unlike inspect.cleandoc(), this compile-time step does not delete blank lines at the start or at "
        "the end of the docstring, so a docstring that begins right after the opening quotes with a "
        "newline still begins with that newline. Tools such as doctest that depend on exact docstring "
        "indentation may need adjusting. "
        "(What's New in Python 3.13, Other Language Changes.)"),
    source_url="https://docs.python.org/3/whatsnew/3.13.html",
    source_title="What's New In Python 3.13 (Other Language Changes: docstring indentation stripping)",
    source_excerpt_summary="Other Language Changes: 'The compiler now strips common leading whitespace from every line in a docstring', with the example output.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.15", []), contrast=("3.14", []),
    code='''
lazy import yaml_missing_pkg
print("startup ok")

def load():
    return yaml_missing_pkg.safe_load("a: 1")

try:
    load()
except ImportError as e:
    print(type(e).__name__)
''',
    scenario="A CLI was refactored for faster startup. The package `yaml_missing_pkg` is NOT installed in the environment. The file runs as a script on CPython 3.15 with default settings.",
    ask="What does running the script produce?",
    answer_type="choice",
    choices=[
        "SyntaxError at compile time; nothing runs",
        "ModuleNotFoundError raised at line 1 before anything is printed",
        "It prints 'startup ok' and then 'ModuleNotFoundError'",
        "It prints 'startup ok' and then 'AttributeError'",
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "PEP 810 (CPython 3.15) introduces explicit lazy imports via the new soft keyword 'lazy', which "
        "can prefix an import or from-import statement at module scope. Executing such a statement does "
        "not locate or execute the module; it binds the name to a lightweight proxy. The real import "
        "happens transparently the first time the bound name is used, for example on attribute access. "
        "If loading fails, say because the module cannot be found, the exception is raised at that point "
        "of first use rather than at the import statement, and its traceback shows both the access site "
        "and the original import line. Missing-module failures use the ordinary import exception types. "
        "Global control is available through -X lazy_imports and PYTHON_LAZY_IMPORTS, and imports inside "
        "try blocks or functions cannot be marked lazy. "
        "(What's New in Python 3.15, 'PEP 810: Explicit lazy imports'.)"),
    source_url="https://docs.python.org/3.15/whatsnew/3.15.html",
    source_title="What's new in Python 3.15 (PEP 810: Explicit lazy imports)",
    source_excerpt_summary="New features > 'PEP 810: Explicit lazy imports', paragraph on failures being raised 'at the point of first use rather than at import time'.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.15", []), contrast=("3.14", []),
    code='''
cfg = frozendict(region="us", retries=3)
print(isinstance(cfg, dict), hash(cfg) == hash(frozendict(retries=3, region="us")))
''',
    scenario="A config loader runs on CPython 3.15 and uses only builtins (no imports).",
    ask=f"What exactly does the script print? Answer with the printed line only. {RUN_TAIL}",
    answer_type="exact", gold=["False True"], stale_answer=["NameError"],
    reference_passage=(
        "PEP 814 adds an immutable mapping type, frozendict, to the builtins module in CPython 3.15. A "
        "frozendict cannot be modified after creation; item assignment raises an error. It is not a "
        "subclass of dict: it inherits directly from object, so code that type-checks against dict needs "
        "updating, for instance to isinstance(arg, (dict, frozendict)) or to collections.abc.Mapping. A "
        "frozendict is hashable whenever all its keys and values are hashable. It remembers insertion "
        "order, but equality comparison and hashing ignore order, so two frozendicts with the same items "
        "in different orders compare equal and hash identically. Several stdlib modules such as json, "
        "copy and pickle accept it. "
        "(What's New in Python 3.15, 'PEP 814: Add frozendict built-in type'.)"),
    source_url="https://docs.python.org/3.15/whatsnew/3.15.html",
    source_title="What's new in Python 3.15 (PEP 814: frozendict)",
    source_excerpt_summary="New features > 'PEP 814: Add frozendict built-in type': not a subclass of dict; hash(a) == hash(b) example with reordered keys.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.15", []), contrast=("3.14", []),
    code='''
with open("legacy.txt", "wb") as f:
    f.write(b"caf\\xe9")      # written by an old cp1252 tool

with open("legacy.txt") as f:
    print(f.read())
''',
    scenario="A batch job runs on Windows Server whose system ANSI code page is cp1252. Python is CPython 3.15; PYTHONUTF8 is not set and no -X options are used. (On CPython 3.14 on the same machine, the job printed the word cafe with an accent.)",
    ask="What happens on CPython 3.15?",
    answer_type="choice",
    choices=[
        "It prints café exactly as on 3.14",
        "It raises UnicodeDecodeError on read()",
        "It prints caf followed by U+FFFD (replacement character)",
        "It prints cafÃ©",
    ],
    gold="B", stale_answer="A",
    reference_passage=(
        "PEP 686 takes effect in CPython 3.15: Python now runs in UTF-8 mode by default, independent of "
        "the operating system locale. Text I/O that does not pass an explicit encoding argument, such as "
        "open('data.txt'), therefore decodes and encodes with UTF-8 using the strict error handler, "
        "where earlier releases on Windows used the ANSI code page reported by "
        "locale.getpreferredencoding(False). The change applies only when no encoding is given. To get "
        "the locale encoding explicitly, pass encoding='locale' (available since 3.10). The previous "
        "behaviour can be restored process-wide with PYTHONUTF8=0 or -X utf8=0. The opt-in "
        "EncodingWarning helps find affected call sites. "
        "(What's New in Python 3.15, Other language changes, PEP 686.)"),
    source_url="https://docs.python.org/3.15/whatsnew/3.15.html",
    source_title="What's new in Python 3.15 (PEP 686: UTF-8 mode by default)",
    source_excerpt_summary="Other language changes, first bullet: 'Python now uses UTF-8 as the default encoding, independent of the system's environment'.",
    extra_notes="Windows-only contrast cannot be executed on the macOS build host; separate run on the build host: sys.flags.utf8_mode is 0 on 3.14.7 and 1 on 3.15.2, and open(...,'w').encoding is 'UTF-8' (locale) on 3.14.7 vs 'utf-8' (UTF-8 mode) on 3.15.2, confirming UTF-8 mode is on by default in 3.15 and that strict UTF-8 decoding of b'caf\\xe9' raises UnicodeDecodeError. Gold rests on PEP 686 / What's New 3.15.",
))

T.append(dict(
    category="runtime_semantics",
    env=("3.14", []), contrast=("3.13", []),
    code='''
import io, os, tarfile, tempfile
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w") as tf:
    info = tarfile.TarInfo("../escape.txt"); info.size = 2
    tf.addfile(info, io.BytesIO(b"hi"))
buf.seek(0)
out = os.path.join(tempfile.mkdtemp(), "out"); os.makedirs(out)
with tarfile.open(fileobj=buf) as tf:
    tf.extractall(out)
print(os.path.exists(os.path.join(out, "..", "escape.txt")))
''',
    scenario="An upload worker unpacks user-supplied tar archives with `extractall()` and no `filter=` argument. It runs on CPython 3.14 with default warning filters.",
    ask="What happens?",
    answer_type="choice",
    choices=[
        "It prints True; the member is written outside out/ with no warning",
        "It emits a DeprecationWarning, writes the member outside out/, and prints True",
        "It raises tarfile.OutsideDestinationError and prints nothing",
        "It silently skips the unsafe member and prints False",
    ],
    gold="C", stale_answer="B",
    reference_passage=(
        "PEP 706 added extraction filters to tarfile. A filter is consulted for each member during "
        "extract() and extractall(); the named filters are 'fully_trusted', 'tar' and 'data'. In "
        "CPython 3.12 and 3.13, calling these methods without a filter argument kept the old, "
        "fully trusted behaviour but emitted a DeprecationWarning announcing a future change. CPython "
        "3.14 makes 'data' the default filter. That filter refuses members with absolute paths, members "
        "whose resolved path would land outside the destination directory, links pointing outside it, "
        "and device files, and it clears unsafe permission bits. A refused member raises an exception "
        "derived from tarfile.FilterError and extraction stops; the archive is not silently trimmed. "
        "(tarfile documentation, 'Extraction filters' and the 'Changed in version 3.14' note.)"),
    source_url="https://docs.python.org/3/library/tarfile.html",
    source_title="tarfile - Read and write tar archive files (Extraction filters)",
    source_excerpt_summary="Module intro: 'Changed in version 3.14: Set the default extraction filter to data ... Previously, the filter strategy was equivalent to fully_trusted'; 'Filter errors' section.",
))

# ===================== numeric_array_semantics (NumPy) =====================
T.append(dict(
    category="numeric_array_semantics",
    env=("3.12", ["numpy==2.4.6"]), contrast=("3.12", ["numpy==1.26.4"]),
    code='''
import numpy as np
x = np.uint8(1) + 300
print(x)
''',
    scenario="A sensor-ingest service pins NumPy 2.4 (CPython 3.12).",
    ask="What happens when the script runs?",
    answer_type="choice",
    choices=[
        "It prints 301 (the result is promoted to int16)",
        "It prints 45 (wrapped to uint8) with a RuntimeWarning",
        "It raises OverflowError because 300 cannot be represented as uint8",
        "It prints 301 (the result is promoted to int64)",
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "NEP 50, adopted in NumPy 2.0, removed value-based casting from type promotion. Values must never "
        "influence the result dtype. Python int, float and complex objects are now treated as 'weakly' "
        "typed: when combined with a NumPy array or a NumPy scalar, the Python number is converted to the "
        "NumPy operand's dtype instead of being inspected to choose a wider type. If that conversion is "
        "impossible because a Python integer does not fit in the target integer dtype, NumPy raises an "
        "error rather than silently upcasting. Previously NumPy examined the Python value and could pick "
        "a larger type, e.g. int16, to hold it. Overflow during the arithmetic itself, as opposed to the "
        "conversion of the Python operand, still wraps with a RuntimeWarning for scalars. "
        "(NEP 50 and the NumPy 2.0 migration guide.)"),
    source_url="https://numpy.org/neps/nep-0050-scalar-promotion.html",
    source_title="NEP 50 - Promotion rules for Python scalars",
    source_excerpt_summary="Abstract and 'Examples of new behaviour' / backward-compatibility table: uint8(1) + 300 raises instead of returning int16 301.",
))

T.append(dict(
    category="numeric_array_semantics",
    env=("3.12", ["numpy==2.4.6"]), contrast=("3.12", ["numpy==1.26.4"]),
    code='''
import numpy as np
vals = [np.float64(0.5), np.int64(2)]
print(vals)
''',
    scenario="A log line formats a Python list of values pulled out of NumPy arrays. The service pins NumPy 2.4 (CPython 3.12).",
    ask="What exactly does the script print? Answer with the printed line only.",
    answer_type="exact", gold=["[np.float64(0.5), np.int64(2)]"], stale_answer=["[0.5, 2]"],
    reference_passage=(
        "NEP 51, implemented in NumPy 2.0, changes the repr of NumPy scalar objects so that the scalar "
        "type is visible. Numeric scalars now render as the constructor call, for example a 32-bit float "
        "holding three shows as np.float32(3.0) instead of a bare 3.0, booleans render as np.True_ and "
        "np.False_, and long doubles are shown with the value in quotes so they round-trip. Only "
        "__repr__ changes: str() of a scalar, and therefore print(scalar) and f-strings without !r, "
        "keep the plain value. Array reprs are unaffected because they already state the dtype. "
        "Containers such as lists, tuples and dicts format their elements with repr, so they pick up "
        "the new form. Doctests and log parsers that captured old output may need updating. "
        "(NEP 51, 'Changing the representation of NumPy scalars'.)"),
    source_url="https://numpy.org/neps/nep-0051-scalar-representation.html",
    source_title="NEP 51 - Changing the representation of NumPy scalars",
    source_excerpt_summary="Abstract and 'Usage and impact': np.float32(3.0) repr becomes 'np.float32(3.0)'; only __repr__ changes, not str.",
))

T.append(dict(
    category="numeric_array_semantics",
    env=("3.12", ["numpy==2.4.6"]), contrast=("3.12", ["numpy==1.26.4"]),
    code='''
import numpy as np
b = np.array([1, 2], dtype=np.int8)
offset = np.int64(1)
print((b + offset).dtype)
''',
    scenario="An image pipeline keeps pixel deltas in int8 to save memory and pins NumPy 2.4 (CPython 3.12).",
    ask="What exactly does the script print? Answer with the dtype name only.",
    answer_type="exact", gold=["int64"], stale_answer=["int8"],
    reference_passage=(
        "NEP 50 (NumPy 2.0) establishes two principles for promotion: values never influence the result "
        "dtype, and NumPy scalars and 0-d arrays behave exactly like N-dimensional arrays of the same "
        "dtype. Under the old rules, when an array was combined with a NumPy scalar or 0-d array, the "
        "scalar's dtype was effectively ignored and only its value was checked to see whether it fit the "
        "array's dtype. Under NEP 50 a NumPy scalar is 'strongly' typed: its dtype takes part in "
        "promotion just as an array's would, so the result uses the usual promotion table for the two "
        "dtypes. Only Python int, float and complex remain 'weak' and adopt the other operand's dtype. "
        "Example from the migration guide: a float32 array plus np.float64(3) now yields a float64 array. "
        "(NEP 50; NumPy 2.0 migration guide.)"),
    source_url="https://numpy.org/doc/stable/numpy_2_0_migration_guide.html",
    source_title="NumPy 2.0 migration guide - Changes to NumPy data type promotion (NEP 50)",
    source_excerpt_summary="'Changes to NumPy data type promotion': np.array([3], dtype=np.float32) + np.float64(3) now returns float64 (scalar precision no longer ignored).",
))

T.append(dict(
    category="numeric_array_semantics",
    env=("3.12", ["numpy==2.4.6"]), contrast=("3.12", ["numpy==1.26.4"]),
    code='''
import numpy as np
readings = np.array([1.0], dtype=np.float16)
print(readings + 1e5)
''',
    scenario="Telemetry is stored as float16 arrays; a calibration step adds a Python float. The service pins NumPy 2.4 (CPython 3.12).",
    ask="What exactly does the script print to stdout (ignore anything written to stderr)? Answer with the printed line only.",
    answer_type="exact", gold=["[inf]"], stale_answer=["[100001.]"],
    reference_passage=(
        "Under NEP 50 (NumPy 2.0 and later) a Python float combined with a NumPy array is 'weakly' typed: "
        "it is cast to the array's floating dtype, and its magnitude is no longer examined to decide "
        "whether a wider dtype is needed. The result of array-plus-Python-float therefore keeps the "
        "array's dtype. NumPy 1.x used value-based logic and would upcast (for example to float64) when "
        "the Python value could not be represented in the smaller type. The migration guide warns that "
        "the new rule can produce lower-precision results and overflow. For reference, IEEE half "
        "precision (float16) has a largest finite value of 65504; out-of-range values round to the "
        "signed overflow value and NumPy emits a RuntimeWarning on stderr. "
        "(NEP 50; NumPy 2.0 migration guide.)"),
    source_url="https://numpy.org/neps/nep-0050-scalar-promotion.html",
    source_title="NEP 50 - Promotion rules for Python scalars",
    source_excerpt_summary="Abstract: Python scalars are 'weakly' typed; np.array(..., dtype=float32) + 2. returns float32; table shows float16 array + 1e5 overflow case.",
))

T.append(dict(
    category="numeric_array_semantics",
    env=("3.12", ["numpy==2.4.6"]), contrast=("3.12", ["numpy==1.26.4"]),
    code='''
import numpy as np
rows = [1, 2, 3]
a = np.array(rows, copy=False)
print(a)
''',
    scenario="A helper uses `copy=False` to 'avoid copies'. The project pins NumPy 2.4 (CPython 3.12).",
    ask="What happens when the script runs?",
    answer_type="choice",
    choices=[
        "It prints [1 2 3]",
        "It prints [1 2 3] and emits a DeprecationWarning about copy=False",
        "It raises ValueError because a copy cannot be avoided",
        "It raises TypeError because copy must be None or True",
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "NumPy 2.0 aligned the copy keyword of np.array and np.asarray with the Python array API "
        "standard. copy=True always copies. copy=None copies only when required and otherwise reuses "
        "the input, which is what copy=False used to mean. copy=False now means a "
        "copy must never be made: if producing the requested array would require copying the input "
        "data, NumPy raises an error instead of quietly copying, which is what NumPy 1.x did with "
        "copy=False. Building an ndarray from a Python list always requires allocating new memory. The "
        "migration guide's advice is that code written as np.array(obj, copy=False) can usually be "
        "changed to np.asarray(obj), which keeps the old semantics on both 1.x and 2.x. "
        "(NumPy 2.0 migration guide, 'Adapting to changes in the copy keyword'.)"),
    source_url="https://numpy.org/doc/stable/numpy_2_0_migration_guide.html",
    source_title="NumPy 2.0 migration guide - Adapting to changes in the copy keyword",
    source_excerpt_summary="Section 'Adapting to changes in the copy keyword': copy=False means a copy must never be made; replace np.array(..., copy=False) with np.asarray(...).",
))

# ===================== dataframe_defaults (pandas) =========================
T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.0.6"]), contrast=("3.12", ["pandas==2.2.3"]),
    code='''
import pandas as pd
s = pd.Series(["a", "b"])
print(s.dtype, s.dtype == object)
''',
    scenario="A validation step checks column dtypes. The project pins pandas 3.0 (CPython 3.12, default options).",
    ask="What exactly does the script print? Answer with the printed line only.",
    answer_type="exact", gold=["str False"], stale_answer=["object True"],
    reference_passage=(
        "pandas 3.0 (PDEP-14) enables a dedicated string data type by default. When a Series, DataFrame "
        "column or IO reader encounters string data, pandas now infers this string dtype instead of NumPy "
        "object dtype; it is backed by PyArrow when installed and otherwise by NumPy object arrays under "
        "the hood. The dtype's short name, as shown in reprs and by printing the dtype, is the same as "
        "the name of Python's built-in text type. It is a distinct pandas extension dtype, so checks "
        "written for object dtype (comparisons against object, select_dtypes on object, and so on) can "
        "behave differently and should be reviewed. The new dtype can hold only strings or missing "
        "values. (What's new in pandas 3.0.0, 'Dedicated string data type by default'.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.0.0.html",
    source_title="What's new in pandas 3.0.0 - Dedicated string data type by default",
    source_excerpt_summary="Enhancements > 'Dedicated string data type by default': old 'dtype: object' vs new 'dtype: str' for pd.Series(['a', 'b']).",
))

T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.0.6"]), contrast=("3.12", ["pandas==2.2.3"]),
    code='''
import pandas as pd
df = pd.DataFrame({"a": [1, 2, 3]})
df["a"][0] = 99
print(df.loc[0, "a"])
''',
    scenario="A notebook-derived cleaning script patches a value. The project pins pandas 3.0 (CPython 3.12, default options).",
    ask="What number does the final line print (stdout only)?",
    answer_type="number", gold=1, stale_answer=99,
    reference_passage=(
        "pandas 3.0 makes Copy-on-Write the only mode. The result of any indexing operation, including "
        "selecting a single DataFrame column as a Series, and the result of any method that returns a new "
        "object, always behaves as a copy from the user's point of view. The only way to modify a "
        "DataFrame is therefore to modify that DataFrame directly, e.g. with df.loc[row, col] = value. "
        "As a consequence, chained assignment, meaning an update performed through two successive "
        "indexing steps, never updates the original object; pandas emits a ChainedAssignmentError "
        "warning when it detects the pattern. Because the behaviour is now consistent, "
        "SettingWithCopyWarning was removed. "
        "(What's new in pandas 3.0.0, 'Consistent copy/view behaviour with Copy-on-Write'.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.0.0.html",
    source_title="What's new in pandas 3.0.0 - Consistent copy/view behaviour with Copy-on-Write",
    source_excerpt_summary="Enhancements > 'Consistent copy/view behaviour with Copy-on-Write': chained assignment 'will stop working'.",
))

T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.0.6"]), contrast=("3.12", ["pandas==2.2.3"]),
    code='''
import pandas as pd
idx = pd.date_range("2024-01-01", periods=3, freq="H")
print(idx)
''',
    scenario="A scheduling job builds an hourly index. The project pins pandas 3.0 (CPython 3.12).",
    ask="What happens when the script runs?",
    answer_type="choice",
    choices=[
        "It prints an hourly DatetimeIndex with no warning",
        "It prints an hourly DatetimeIndex and emits a FutureWarning recommending 'h'",
        "It raises ValueError for an invalid frequency",
        "It prints a half-month DatetimeIndex because 'H' is read as a half-month alias",
    ],
    gold="C", stale_answer="B",
    reference_passage=(
        "pandas 2.2 deprecated several uppercase frequency strings in favour of lowercase or "
        "suffixed forms: for example 'H' for hours became 'h', 'BH' became 'bh', 'T' and 'S' became "
        "'min' and 's', and month/quarter/year-end aliases such as 'M', 'Q' and 'Y' became 'ME', 'QE' and "
        "'YE'. During the 2.2 and 2.3 series the old strings kept working but emitted a FutureWarning. "
        "pandas 3.0 enforces these deprecations: the removed strings are no longer recognised as "
        "frequency aliases or Timedelta units anywhere they were accepted, including date_range, "
        "resample, offsets and to_offset, and passing them is treated like any other unknown frequency. "
        "(What's new in pandas 3.0.0, 'Removal of prior version deprecations/changes'.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.0.0.html",
    source_title="What's new in pandas 3.0.0 - Removal of prior version deprecations",
    source_excerpt_summary="Other Removals: 'Enforced deprecation of strings H, BH, and CBH denoting frequencies in Hour, BusinessHour, CustomBusinessHour'.",
))

T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.0.6"]), contrast=("3.12", ["pandas==2.2.3"]),
    code='''
import pandas as pd
ts = pd.to_datetime(["1970-01-01 00:00:01"])
print(ts.astype("int64")[0])
''',
    scenario="An export step converts parsed timestamps to integers for a downstream system. The project pins pandas 3.0 (CPython 3.12).",
    ask="What number does the script print?",
    answer_type="number", gold=1000000, stale_answer=1000000000,
    reference_passage=(
        "pandas 3.0 stops forcing nanosecond resolution for datetime64 data. Instead it infers a "
        "resolution (unit) for the output dtype. The rules: when parsing strings, the default unit is "
        "microseconds, falling back to nanoseconds only when a string actually carries nanosecond "
        "digits; stdlib datetime objects keep microseconds; numpy datetime64 inputs keep their own unit "
        "(capped to the seconds-to-nanoseconds range). This also affects IO readers such as read_csv. "
        "The release notes single out integer conversion as the main place users will notice: casting a "
        "datetime64 array to int64 returns the count of the array's own units since the Unix epoch, so "
        "the magnitude depends on the unit. Use as_unit() to pick a resolution explicitly. "
        "(What's new in pandas 3.0.0, 'Datetime/timedelta resolution inference'.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.0.0.html",
    source_title="What's new in pandas 3.0.0 - Datetime/timedelta resolution inference",
    source_excerpt_summary="'Datetime/timedelta resolution inference': parsing strings now defaults to microseconds; warning about converting to integers.",
))

T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.0.6"]), contrast=("3.12", ["pandas==2.2.3"]),
    code='''
import pandas as pd
ts = pd.Timestamp("2026-03-07 12:00", tz="America/New_York")
print(ts + pd.offsets.Day(1))
''',
    scenario="A reminder service schedules the next run one day later in US Eastern time; US daylight saving time begins at 02:00 on 2026-03-08. The project pins pandas 3.0 (CPython 3.12).",
    ask="What exactly does the script print? Answer with the printed line only.",
    answer_type="exact", gold=["2026-03-08 12:00:00-04:00"], stale_answer=["2026-03-08 13:00:00-04:00"],
    reference_passage=(
        "In pandas releases before 3.0, the offsets.Day offset represented a fixed span of 24 elapsed "
        "hours and ignored daylight-saving transitions, so adding it to a timezone-aware Timestamp "
        "across a DST change shifted the wall-clock time. pandas 3.0 redefines Day as a calendar day: it "
        "preserves the local time of day across DST transitions, consistent with how date_range is "
        "expected to behave. Side effects listed in the release notes: Day(n) no longer equals Hour(24*n), "
        "Day no longer supports division, Timedelta no longer accepts Day objects, and adding a Day to a "
        "timezone-aware value may now land on an ambiguous or non-existent local time, which raises. "
        "(What's new in pandas 3.0.0, 'Changed behavior of pd.offsets.Day to always represent calendar-day'.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.0.0.html",
    source_title="What's new in pandas 3.0.0 - pd.offsets.Day is a calendar day",
    source_excerpt_summary="'Changed behavior of pd.offsets.Day to always represent calendar-day', old vs new behaviour example across the March DST change.",
))

T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.0.6"]), contrast=("3.12", ["pandas==2.2.3"]),
    code='''
import pandas as pd
codes = pd.Series(["a", "b"])
codes[0] = 5
print(codes.tolist())
''',
    scenario="A cleanup step overwrites a code column with an integer placeholder. The project pins pandas 3.0 (CPython 3.12, default options).",
    ask=f"What exactly does the script print? Answer with the printed line only. {RUN_TAIL}",
    answer_type="exact", gold=["TypeError"], stale_answer=["[5, 'b']"],
    reference_passage=(
        "With pandas 3.0, string data is inferred as the new dedicated string dtype by default instead "
        "of NumPy object dtype (PDEP-14). The main characteristics listed in the release notes: it is "
        "inferred automatically for string data; it can only hold strings or missing values, unlike "
        "object dtype, which accepts arbitrary Python objects; and its missing-value sentinel follows the "
        "same semantics as other default dtypes. In particular, setting an element of such a Series to a "
        "non-string value fails instead of silently upcasting the column to object as pandas 2.x did. "
        "To keep mixed values, convert first with astype(object). "
        "(What's new in pandas 3.0.0, 'Dedicated string data type by default'.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.0.0.html",
    source_title="What's new in pandas 3.0.0 - Dedicated string data type by default",
    source_excerpt_summary="'Dedicated string data type by default': 'The str dtype can only hold strings (or missing values) ... (setitem with non string fails)'.",
))

T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.1.2"]), contrast=("3.12", ["pandas==3.0.6"]),
    code='''
import io, pandas as pd
csv = io.StringIO("zip\\n02134\\n02134\\n10001\\n")
df = pd.read_csv(csv, dtype="category")
print(df["zip"].cat.categories.tolist())
''',
    scenario="A CRM import reads ZIP codes as a categorical column. The project pins pandas 3.1 (CPython 3.12, default C engine).",
    ask="What exactly does the script print? Answer with the printed line only.",
    answer_type="exact", gold=["[2134, 10001]"], stale_answer=["['02134', '10001']"],
    reference_passage=(
        "pandas 3.1 changes how read_csv handles dtype='category' with the default C engine and the "
        "python engine. Previously these engines always produced string categories, even for columns "
        "whose values were numeric or boolean, while the pyarrow engine inferred typed categories. All "
        "engines now infer numeric and boolean categories, and so do read_table, read_fwf and read_excel. "
        "The release notes flag identifier-like columns as the thing to watch: values such as account "
        "numbers or postal codes that look numeric now get integer categories, losing leading zeros just "
        "as they would without dtype='category'. To keep text categories, read the column with "
        "dtype='str' and then call astype('category'). "
        "(What's new in pandas 3.1.0, Notable bug fixes.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.1.0.html",
    source_title="What's new in pandas 3.1.0 - read_csv with dtype='category' infers numeric and boolean categories",
    source_excerpt_summary="Notable bug fixes > 'read_csv() with dtype=\"category\" infers numeric and boolean categories' (GH 56044).",
))

T.append(dict(
    category="dataframe_defaults",
    env=("3.12", ["pandas==3.1.2"]), contrast=("3.12", ["pandas==2.2.3"]),
    code='''
import pandas as pd
epochs = [1767225600, 1767229200]
print(pd.to_datetime(epochs, unit="s").dtype)
''',
    scenario="An ingestion job converts Unix epoch seconds to datetimes before writing Parquet. The project pins pandas 3.1 (CPython 3.12).",
    ask="What exactly does the script print? Answer with the dtype only.",
    answer_type="exact", gold=["datetime64[us]"], stale_answer=["datetime64[ns]"],
    reference_passage=(
        "pandas 3.0 moved away from always using nanosecond resolution for datetime64 and timedelta64 "
        "data, but for numeric input it initially reused the unit argument (the unit used to interpret "
        "the numbers) as the resolution of the result, which led to surprising rounding in later "
        "arithmetic. pandas 3.1 makes construction from numeric input consistent with the string case: "
        "to_datetime, to_timedelta, Timestamp and Timedelta still use unit= only to interpret the "
        "numbers, while the resulting dtype defaults to microsecond resolution, or nanoseconds when the "
        "input's precision requires it. Use as_unit() after construction, or cast integers directly to a "
        "datetime64 dtype with the desired unit, if a specific resolution is needed. "
        "(What's new in pandas 3.1.0, 'Datetime/timedelta resolution for numeric input'.)"),
    source_url="https://pandas.pydata.org/docs/whatsnew/v3.1.0.html",
    source_title="What's new in pandas 3.1.0 - Datetime/timedelta resolution for numeric input",
    source_excerpt_summary="Backwards incompatible API changes > 'Datetime/timedelta resolution for numeric input': to_datetime([1, 2], unit='s').dtype example.",
    extra_notes="Three-way history: pandas 2.x gives datetime64[ns]; pandas 3.0.x gives datetime64[s] (unit reused as resolution); pandas 3.1 gives the gold. Stale answer recorded is the long-standing 2.x value; 3.0's value is also wrong.",
))

# ===================== framework_migration (Pydantic / SQLAlchemy) =========
T.append(dict(
    category="framework_migration",
    env=("3.12", ["pydantic==2.14.4"]), contrast=("3.12", ["pydantic==1.10.27"]),
    code='''
from pydantic import BaseModel

class Cfg(BaseModel):
    tags: list = []
    class Config:
        allow_mutation = False

c = Cfg()
try:
    c.tags = ["x"]
    print("assigned", c.tags)
except Exception as e:
    print(type(e).__name__)
''',
    scenario="A settings model written for an older Pydantic is now run under Pydantic 2.14 (CPython 3.12). The code was not otherwise changed.",
    ask="What does the script print to stdout?",
    answer_type="choice",
    choices=[
        "TypeError",
        "ValidationError",
        "assigned ['x']",
        "AttributeError",
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "Pydantic V2 reorganised model configuration. Configuration is normally given through the "
        "model_config attribute (a ConfigDict); a nested class Config is still accepted but deprecated. "
        "Several V1 config keys were renamed or removed. allow_mutation was removed; immutability is "
        "now requested with frozen=True, the inverse sense. When V2 meets a config key it no longer "
        "recognises, it does not raise: it emits a UserWarning at class-creation time listing the keys "
        "that have changed, and otherwise ignores them. Model instances are mutable by default unless "
        "frozen is enabled, and assignments are not re-validated unless validate_assignment is set. "
        "(Pydantic Migration Guide, 'Changes to config'.)"),
    source_url="https://docs.pydantic.dev/latest/migration/",
    source_title="Pydantic Migration Guide (V1 to V2) - Changes to config",
    source_excerpt_summary="'Changes to config': 'allow_mutation -- this has been removed. You should be able to use frozen equivalently (inverse of current use).'",
))

T.append(dict(
    category="framework_migration",
    env=("3.12", ["pydantic==2.14.4"]), contrast=("3.12", ["pydantic==1.10.27"]),
    code='''
from pydantic import BaseModel

class Line(BaseModel):
    qty: int

print(Line(qty=1.5))
''',
    scenario="An order API receives a JSON number for quantity. The service pins Pydantic 2.14 (CPython 3.12, default lax mode, no custom validators).",
    ask="What happens?",
    answer_type="choice",
    choices=[
        "It prints qty=1",
        "It prints qty=1.5",
        "It raises ValidationError",
        "It prints qty=2",
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "Pydantic V2 tightened type coercion even in its default lax mode. For an int field, V1 accepted "
        "any float and truncated it toward zero. V2 accepts a float only when it has no fractional part "
        "(e.g. 10.0); a float with a fractional component is rejected with the error type int_from_float "
        "('got a number with a fractional part'). Other V2 coercion changes in the same section: str "
        "fields no longer accept int or float input, and bytes are only accepted for str in some modes. "
        "Rejected input surfaces as the standard validation exception carrying the error list, rather "
        "than a silently changed value. "
        "(Pydantic Migration Guide, 'Changes to Pydantic types' / conversion table.)"),
    source_url="https://docs.pydantic.dev/latest/migration/",
    source_title="Pydantic Migration Guide (V1 to V2) - int coercion from float",
    source_excerpt_summary="Migration guide example: Model(x=10.2) fails with 'Input should be a valid integer, got a number with a fractional part [type=int_from_float]'.",
))

T.append(dict(
    category="framework_migration",
    env=("3.12", ["pydantic==2.14.4"]), contrast=("3.12", ["pydantic==1.10.27"]),
    code='''
from typing import Optional
from pydantic import BaseModel

class Job(BaseModel):
    name: str
    retries: Optional[int]

print(Job(name="nightly"))
''',
    scenario="A job-spec model is created from a payload that omits `retries`. The service pins Pydantic 2.14 (CPython 3.12).",
    ask="What happens?",
    answer_type="choice",
    choices=[
        "It prints name='nightly' retries=None",
        "It raises ValidationError reporting retries as a missing field",
        "It prints name='nightly' retries=0",
        "It raises TypeError: __init__() missing 1 required argument",
    ],
    gold="B", stale_answer="A",
    reference_passage=(
        "Pydantic V2 changed how required fields are determined so that it matches dataclasses. Whether "
        "a field is required depends only on whether it has a default value; the annotation alone never "
        "supplies one. Annotating a field as Optional[T] (equivalently T | None) only widens the set of "
        "accepted values to include None. It does not give the field a default of None, which is what "
        "Pydantic V1 did implicitly, and the migration guide calls this out as a breaking change from V1. "
        "To make the field optional to provide, write an explicit default, e.g. Optional[int] = None. "
        "Fields annotated as Any likewise no longer default to None. "
        "(Pydantic Migration Guide, 'Required, optional, and nullable fields'.)"),
    source_url="https://docs.pydantic.dev/latest/migration/",
    source_title="Pydantic Migration Guide (V1 to V2) - Required, optional, and nullable fields",
    source_excerpt_summary="'Required, optional, and nullable fields': 'A field annotated as typing.Optional[T] will be required ... (This is a breaking change from V1.)'.",
))

T.append(dict(
    category="framework_migration",
    env=("3.12", ["pydantic==2.14.4"]), contrast=("3.12", ["pydantic==1.10.27"]),
    code='''
from pydantic import BaseModel

class User(BaseModel):
    name: str
    tags: list[str] = []

print(User(name="a", tags=["x"]).json())
''',
    scenario="A webhook signer computes an HMAC over the exact JSON text. The service pins Pydantic 2.14 (CPython 3.12) and still calls the old method name.",
    ask="What does the script print to stdout (ignore stderr)?",
    answer_type="choice",
    choices=[
        '{"name": "a", "tags": ["x"]}',
        '{"name":"a","tags":["x"]}',
        "{'name': 'a', 'tags': ['x']}",
        "Nothing: AttributeError, because .json() was removed",
    ],
    gold="B", stale_answer="A",
    reference_passage=(
        "In Pydantic V2 the BaseModel methods were renamed with a model_ prefix: dict() became "
        "model_dump(), json() became model_dump_json(), parse_obj() became model_validate(), and so on. "
        "The old names are retained as deprecated aliases that still work but emit a deprecation warning, "
        "and passing V1-only arguments such as indent or ensure_ascii to the old json() can give "
        "confusing errors. Serialization is performed by pydantic-core, and the migration guide notes "
        "that model_dump_json() output is compacted to save space, so it does not always match "
        "json.dumps() output with Python's default separators; to align them you can call json.dumps "
        "with separators=(',', ':'). "
        "(Pydantic Migration Guide, 'Changes to pydantic.BaseModel'.)"),
    source_url="https://docs.pydantic.dev/latest/migration/",
    source_title="Pydantic Migration Guide (V1 to V2) - Changes to pydantic.BaseModel",
    source_excerpt_summary="'Changes to pydantic.BaseModel': method rename table (json() -> model_dump_json()); 'model_dump_json() results are compacted in order to save space'.",
))

T.append(dict(
    category="framework_migration",
    env=("3.12", ["sqlalchemy==2.0.59"]), contrast=("3.12", ["sqlalchemy==1.4.54"]),
    code='''
import sqlalchemy as sa
eng = sa.create_engine("sqlite://")
with eng.connect() as conn:
    print(conn.execute("select 1").scalar())
''',
    scenario="A health check runs a raw SQL string. The service pins SQLAlchemy 2.0 (CPython 3.12).",
    ask="What happens?",
    answer_type="choice",
    choices=[
        "It prints 1",
        "It prints 1 and emits a RemovedIn20Warning",
        "It raises sqlalchemy.exc.ObjectNotExecutableError",
        "It raises sqlite3.ProgrammingError from the DBAPI driver",
    ],
    gold="C", stale_answer="A",
    reference_passage=(
        "SQLAlchemy 2.0 made Connection.execute() strict about its first argument. In 1.x a plain Python "
        "string was implicitly coerced into textual SQL (1.4 only warned about this under the "
        "RemovedIn20Warning mechanism). In 2.0 that coercion is gone: execute() accepts only executable "
        "SQL expression constructs, and a bare str is rejected as not being an executable object. "
        "Textual SQL must now be wrapped explicitly in the text() construct, or sent through "
        "Connection.exec_driver_sql() to pass it straight to the DBAPI. Restricting input to text() also "
        "standardises the bound-parameter format and makes literal SQL explicit for security review. "
        "(SQLAlchemy 2.0 Major Migration Guide, 'execute() method more strict, execution options are "
        "more prominent'.)"),
    source_url="https://docs.sqlalchemy.org/en/20/changelog/migration_20.html",
    source_title="SQLAlchemy 2.0 - Major Migration Guide (execute() method more strict)",
    source_excerpt_summary="'execute() method more strict ...': 'direct string SQL not supported; use text() or exec_driver_sql() method'.",
))

T.append(dict(
    category="framework_migration",
    env=("3.12", ["sqlalchemy==2.0.59"]), contrast=("3.12", ["sqlalchemy==1.4.54"]),
    code='''
import sqlalchemy as sa
eng = sa.create_engine("sqlite:///app.db")
with eng.begin() as c:
    c.execute(sa.text("create table if not exists t (x int)"))
with eng.connect() as c:
    c.execute(sa.text("insert into t values (1)"))
with eng.connect() as c:
    print(c.execute(sa.text("select count(*) from t")).scalar())
''',
    scenario="A migration script runs once against a fresh SQLite file (app.db does not exist beforehand). The service pins SQLAlchemy 2.0 (CPython 3.12).",
    ask="What number does the script print?",
    answer_type="number", gold=0, stale_answer=1,
    reference_passage=(
        "SQLAlchemy 2.0 removed library-level autocommit from both Core and the ORM. In 1.x, a Connection "
        "used outside an explicit transaction would detect data-changing statements such as INSERT, "
        "UPDATE and DELETE and commit them automatically. In 2.0 a Connection 'autobegins' a transaction "
        "on the first statement it executes, and that transaction stays open until the code calls "
        "Connection.commit() or Connection.rollback(), a pattern the docs call 'commit as you go'. If the "
        "connection is closed or returned to the pool without a commit, the open transaction is rolled "
        "back. Engine.begin() provides a block that commits automatically on success. Driver-level "
        "autocommit can still be requested through isolation_level='AUTOCOMMIT'. "
        "(SQLAlchemy 2.0 Major Migration Guide, 'Library-level (but not driver level) Autocommit removed'.)"),
    source_url="https://docs.sqlalchemy.org/en/20/changelog/migration_20.html",
    source_title="SQLAlchemy 2.0 - Major Migration Guide (Autocommit removed)",
    source_excerpt_summary="'Library-level (but not driver level) Autocommit removed from both Core and ORM' and 'commit as you go' / autobegin description.",
))

T.append(dict(
    category="framework_migration",
    env=("3.12", ["sqlalchemy==2.1.10", "psycopg2-binary", "psycopg[binary]"]),
    contrast=("3.12", ["sqlalchemy==2.0.59", "psycopg2-binary", "psycopg[binary]"]),
    code='''
import sqlalchemy as sa
eng = sa.create_engine("postgresql://app:secret@db.internal/app")
print(eng.dialect.driver)
''',
    scenario="A container image has both psycopg2 and psycopg (version 3) installed. The service pins SQLAlchemy 2.1 (CPython 3.12) and uses a plain `postgresql://` URL with no `+driver` suffix.",
    ask="Which DBAPI driver does this engine use, i.e. what does the script print?",
    answer_type="choice",
    choices=[
        "psycopg2",
        "psycopg (the psycopg 3 driver)",
        "asyncpg",
        "pg8000",
    ],
    gold="B", stale_answer="A",
    reference_passage=(
        "SQLAlchemy 2.1 changed the default DBAPI used by the PostgreSQL dialect. A URL of the form "
        "postgresql://user:pass@host/dbname, with no explicit driver suffix, now selects the modern "
        "successor driver from the psycopg project, version 3, published on PyPI under the name without "
        "a version digit, rather than the older psycopg2 package that had been the implicit default for "
        "many years. Applications that must keep psycopg2 should say so explicitly with a "
        "postgresql+psycopg2:// URL. The same release also switched the default Oracle driver to "
        "python-oracledb, and the asyncio greenlet dependency is no longer installed by default. "
        "(What's New in SQLAlchemy 2.1, 'Default PostgreSQL driver changed'.)"),
    source_url="https://docs.sqlalchemy.org/en/21/changelog/migration_21.html",
    source_title="What's New in SQLAlchemy 2.1? - Default PostgreSQL driver changed to psycopg (psycopg 3)",
    source_excerpt_summary="PostgreSQL > 'Default PostgreSQL driver changed to psycopg (psycopg 3)': 'The default DBAPI driver ... has been changed from psycopg2 to psycopg'.",
))

# ===================== deprecation_removal =================================
T.append(dict(
    category="deprecation_removal",
    env=("3.14", []), contrast=("3.13", []),
    code='''
import ast

class Counter(ast.NodeVisitor):
    def __init__(self):
        self.n = 0
    def visit_Num(self, node):
        self.n += 1

c = Counter()
c.visit(ast.parse("total = 1 + 2"))
print(c.n)
''',
    scenario="An old lint plugin counts numeric literals with an AST visitor. It now runs on CPython 3.14.",
    ask="What number does the script print?",
    answer_type="number", gold=0, stale_answer=2,
    reference_passage=(
        "Since Python 3.8 every literal is parsed into an ast.Constant node, and the older node classes "
        "ast.Num, ast.Str, ast.Bytes, ast.NameConstant and ast.Ellipsis survived only as deprecated "
        "aliases, warning since 3.12. For compatibility, ast.NodeVisitor also dispatched Constant nodes "
        "to legacy visit_Num, visit_Str, visit_Bytes, visit_NameConstant and visit_Ellipsis methods when a "
        "subclass defined them and no visit_Constant. CPython 3.14 removes those alias classes, and as a "
        "consequence user-defined legacy visit_ methods are no longer called when a NodeVisitor walks a "
        "tree; the generic traversal simply continues. Code must implement visit_Constant instead. "
        "(What's New in Python 3.14, Removed > ast.)"),
    source_url="https://docs.python.org/3/whatsnew/3.14.html",
    source_title="What's New in Python 3.14 - Removed: ast",
    source_excerpt_summary="Removed > ast: Bytes/Ellipsis/NameConstant/Num/Str removed; 'user-defined visit_Num, visit_Str ... methods ... will no longer be called'.",
))

T.append(dict(
    category="deprecation_removal",
    env=("3.14", []), contrast=("3.13", []),
    code='''
class Qty:
    def __trunc__(self):
        return 3

print(int(Qty()))
''',
    scenario="A units library defines only `__trunc__` on its quantity type. It now runs on CPython 3.14.",
    ask=f"What does the script print? {RUN_TAIL}",
    answer_type="exact", gold=["TypeError"], stale_answer=["3"],
    reference_passage=(
        "Historically int(x) tried, in order, x.__int__(), x.__index__() and finally x.__trunc__(), so a "
        "class defining only __trunc__ could still be converted with int(). Delegation to __trunc__ was "
        "deprecated in Python 3.11. In CPython 3.14 the int() constructor no longer delegates to "
        "__trunc__ at all; a class that wants to support conversion with int() must implement __int__ or "
        "__index__. math.trunc() continues to call __trunc__. An object offering none of the supported "
        "hooks is treated like any other unsupported argument type to int(). "
        "(What's New in Python 3.14, Other language changes > Built-ins.)"),
    source_url="https://docs.python.org/3/whatsnew/3.14.html",
    source_title="What's New in Python 3.14 - Built-ins: int() no longer delegates to __trunc__()",
    source_excerpt_summary="Other language changes > Built-ins: 'The int() function no longer delegates to __trunc__()' (gh-119743).",
))

T.append(dict(
    category="deprecation_removal",
    env=("3.14", []), contrast=("3.13", []),
    code='''
import asyncio

loop = asyncio.get_event_loop()
print(type(loop).__name__)
''',
    scenario="A legacy startup script grabs an event loop at module level, before any loop is running or set. It runs on CPython 3.14 on Linux.",
    ask=f"What does the script print? {RUN_TAIL}",
    answer_type="exact", gold=["RuntimeError"], stale_answer=["_UnixSelectorEventLoop"],
    reference_passage=(
        "asyncio.get_event_loop() historically created a new event loop implicitly when called from the "
        "main thread with no current loop set. Python 3.10 to 3.13 progressively deprecated that "
        "implicit creation, emitting DeprecationWarning in some situations while still returning a new "
        "loop. In CPython 3.14 the function no longer creates a loop implicitly: if there is no current "
        "event loop it signals an error, the same error type it has long used when called from a "
        "non-main thread without a loop ('There is no current event loop in thread ...'). Most uses can "
        "be replaced with asyncio.run(), or with asyncio.new_event_loop() plus set_event_loop(). "
        "(What's New in Python 3.14, Removed > asyncio.)"),
    source_url="https://docs.python.org/3/whatsnew/3.14.html",
    source_title="What's New in Python 3.14 - Removed: asyncio.get_event_loop() no longer creates a loop",
    source_excerpt_summary="Removed > asyncio: 'asyncio.get_event_loop() now raises a RuntimeError if there is no current event loop, and no longer implicitly creates an event loop'.",
))

T.append(dict(
    category="deprecation_removal",
    env=("3.15", []), contrast=("3.14", []),
    code='''
from datetime import datetime

d = datetime.strptime("03-15", "%m-%d")
print(d.year, d.month, d.day)
''',
    scenario="A log parser reads month-day stamps that have no year. It runs on CPython 3.15 with default warning filters.",
    ask="What happens?",
    answer_type="choice",
    choices=[
        "It prints 1900 3 15",
        "It prints 1900 3 15 and emits a DeprecationWarning",
        "It raises ValueError",
        "It prints 2026 3 15 (the current year is assumed)",
    ],
    gold="C", stale_answer="B",
    reference_passage=(
        "datetime.strptime() fills in 1900 when the format has no year directive. Because 1900 is not a "
        "leap year, a format that parses a day of month without a year cannot parse 29 February, which "
        "made such formats ambiguous. Python 3.13 deprecated format strings that contain %d (day of "
        "month) without any year directive, emitting a DeprecationWarning while still returning the "
        "1900-based result. CPython 3.15 finishes the removal: strptime() now fails with a ValueError "
        "whenever the format string contains %d without a year directive, regardless of the input. The "
        "fix is to include a year in both the input and the format, e.g. by prefixing a known year. "
        "(What's New in Python 3.15, Removed > datetime; cpython issue 70647.)"),
    source_url="https://docs.python.org/3.15/whatsnew/3.15.html",
    source_title="What's new in Python 3.15 - Removed: datetime.strptime %d without year",
    source_excerpt_summary="Removed > datetime: 'strptime() now raises ValueError when the format string contains %d (day of month) without a year directive. This has been deprecated since Python 3.13.'",
))

T.append(dict(
    category="deprecation_removal",
    env=("3.12", ["numpy==2.4.6"]), contrast=("3.12", ["numpy==2.3.5"]),
    code='''
import numpy as np
y = [1.0, 2.0, 3.0]
print(np.trapz(y))
''',
    scenario="A metrics notebook integrates a curve with the trapezoid rule. The environment was just upgraded to NumPy 2.4 (CPython 3.12).",
    ask=f"What does the script print? {RUN_TAIL}",
    answer_type="exact", gold=["AttributeError"], stale_answer=["4.0"],
    reference_passage=(
        "NumPy 2.0 renamed np.trapz to np.trapezoid (matching the array API standard naming) and "
        "deprecated the old name; through the 2.0 to 2.3 series np.trapz still worked but emitted a "
        "DeprecationWarning. NumPy 2.4.0's release notes list it under expired deprecations, "
        "'Removal of deprecated functions and arguments': numpy.trapz is gone, together with the "
        "non-functional disp function and the no-op bias and ddof arguments of corrcoef. The same "
        "release also removed numpy.in1d in favour of numpy.isin. Code should call np.trapezoid or use "
        "scipy.integrate. A removed top-level name is simply no longer present in the numpy namespace. "
        "(NumPy 2.4.0 Release Notes, Expired deprecations.)"),
    source_url="https://numpy.org/doc/stable/release/2.4.0-notes.html",
    source_title="NumPy 2.4.0 Release Notes - Expired deprecations",
    source_excerpt_summary="Expired deprecations > 'Removal of deprecated functions and arguments': 'numpy.trapz - deprecated since NumPy 2.0 ... Use numpy.trapezoid'.",
))

T.append(dict(
    category="deprecation_removal",
    env=("3.12", ["numpy==2.5.5"]), contrast=("3.12", ["numpy==2.4.6"]),
    code='''
import numpy as np
u = [1, 2]
v = [3, 4]
print(np.cross(u, v))
''',
    scenario="A 2-D geometry helper computes the z-component of a cross product. The environment pins NumPy 2.5 (CPython 3.12) with default warning filters.",
    ask="What happens?",
    answer_type="choice",
    choices=[
        "It prints -2",
        "It prints -2 and emits a DeprecationWarning",
        "It raises ValueError",
        "It prints [ 0  0 -2]",
    ],
    gold="C", stale_answer="B",
    reference_passage=(
        "np.cross historically accepted 2-element vectors and treated them as 3-D vectors with a zero z "
        "component, returning just the scalar z component of the result. NumPy 2.0 deprecated support "
        "for 2-dimensional vectors, emitting a DeprecationWarning that recommends using 3-element "
        "vectors instead. NumPy 2.5.0 lists this among its expired deprecations: numpy.cross no longer "
        "supports 2-dimensional vectors, and both inputs must now be (arrays of) 3-element vectors, with "
        "anything else rejected as an invalid argument value. For the 2-D 'scalar cross product' use "
        "u[0]*v[1] - u[1]*v[0] explicitly. "
        "(NumPy 2.5.0 Release Notes, Expired deprecations.)"),
    source_url="https://numpy.org/doc/stable/release/2.5.0-notes.html",
    source_title="NumPy 2.5.0 Release Notes - Expired deprecations",
    source_excerpt_summary="Expired deprecations: 'numpy.cross no longer supports 2-dimensional vectors. (Deprecated since 2.0)' (gh-30461).",
))

PILOT = {1, 6, 12, 13, 18, 19, 23, 28, 33, 34}  # 1-based positions in T used for the pilot


# --------------------------------------------------------------------------
def run_snippet(env, code):
    py, pkgs = env
    d = tempfile.mkdtemp(prefix="vs_")
    f = Path(d) / "job.py"
    f.write_text(code.strip() + "\n")
    if pkgs:
        cmd = [UV, "run", "-q", "--no-project", "--python", PY[py]]
        for p in pkgs:
            cmd += ["--with", p]
        cmd += ["python", "job.py"]
    else:
        cmd = [PY[py], "job.py"]
    envv = dict(os.environ, SQLALCHEMY_SILENCE_UBER_WARNING="1")
    envv.pop("PYTHONUTF8", None)
    r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, env=envv, timeout=600)
    out = r.stdout.strip()
    err_lines = [l for l in r.stderr.splitlines() if l.strip()]
    warns = sorted({l.split(":", 3)[-2].strip() for l in err_lines
                    if "Warning:" in l and l.count(":") >= 3})
    exc = ""
    if r.returncode != 0:
        for l in reversed(err_lines):
            m = re.match(r"^([A-Za-z_][\w.]*(?:Error|Exception|Exit|Interrupt))\b", l)
            if m:
                exc = m.group(1)
                break
    s = f"stdout={out!r}"
    if exc:
        s += f"; uncaught={exc}"
    if warns:
        s += f"; warnings={warns}"
    return s


def main():
    do_run = "--run" in sys.argv
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    tasks = []
    n_choice = 0
    for i, t in enumerate(T, 1):
        tid = f"coding-{i:03d}"
        key = json.dumps([t["env"], t["contrast"], t["code"]])
        if do_run or key not in cache:
            print(f"running {tid} ...", file=sys.stderr)
            cache[key] = {"pinned": run_snippet(t["env"], t["code"]),
                          "contrast": run_snippet(t["contrast"], t["code"])}
        obs = cache[key]
        notes = (f"Executed as job.py. PINNED {env_label(t['env'])}: {obs['pinned']}. "
                 f"CONTRAST {env_label(t['contrast'])}: {obs['contrast']}.")
        if t.get("extra_notes"):
            notes += " " + t["extra_notes"]
        row = {
            "id": tid,
            "category": t["category"],
            "question": q(t["scenario"], t["code"], t["ask"]),
            "answer_type": t["answer_type"],
        }
        gold, stale = t["gold"], t.get("stale_answer")
        if t["answer_type"] == "choice":
            # Rotate options so correct letters are balanced across the suite
            # (authoring order put most golds at C). Rotation keeps option order.
            n = len(t["choices"])
            target = "ABCD"[n_choice % 4] if n >= 4 else "ABC"[n_choice % 3]
            n_choice += 1
            shift = (ord(target) - ord(gold)) % n
            rot = [None] * n
            for k, c in enumerate(t["choices"]):
                rot[(k + shift) % n] = c
            remap = lambda L: chr(ord("A") + (ord(L) - ord("A") + shift) % n)
            row["choices"] = rot
            gold = remap(gold)
            stale = remap(stale) if stale else stale
        row["gold"] = gold
        if stale is not None:
            row["stale_answer"] = stale
        row.update({
            "reference_passage": t["reference_passage"],
            "source_url": t["source_url"],
            "source_title": t["source_title"],
            "source_excerpt_summary": t["source_excerpt_summary"],
            "verified": False,
            "notes": notes,
            "pinned_env": env_label(t["env"]),
            "pilot": i in PILOT,
        })
        tasks.append(row)
    CACHE.write_text(json.dumps(cache, indent=1))
    # verification status is merged from verification.jsonl
    ver = {}
    vpath = SUITE / "verification.jsonl"
    if vpath.exists():
        for line in vpath.read_text().splitlines():
            if line.strip():
                v = json.loads(line)
                ver[v["id"]] = v
    only = os.environ.get("ONLY_PILOT") == "1"
    with open(SUITE / "tasks.jsonl", "w") as fh:
        for row in tasks:
            if only and not row["pilot"]:
                continue
            v = ver.get(row["id"])
            row["verified"] = bool(v and v.get("agrees") is True)
            row = {k: val for k, val in row.items() if k != "pilot"}
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {sum(1 for r in tasks if not only or r['pilot'])} tasks", file=sys.stderr)


if __name__ == "__main__":
    main()
