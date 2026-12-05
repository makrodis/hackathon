"""Suite discovery and loading.

A suite is a directory under suites/ containing tasks.jsonl. control_pool.jsonl
is optional (tasks without an inline control_passage need it).
"""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SUITES_DIR = REPO_ROOT / "suites"
EXAMPLE_SUITE = "example"


def discover_suites(include_example: bool = False,
                    names: list[str] | None = None) -> tuple[list[Path], list[str]]:
    """Return (suite_dirs, notes).

    Default: every suites/*/ with a tasks.jsonl, except the example suite
    unless include_example. Explicit `names` are honored even for example.
    Suites missing tasks.jsonl produce a skip note.
    """
    notes: list[str] = []
    if names:
        dirs = []
        for n in names:
            d = SUITES_DIR / n
            if not d.is_dir():
                notes.append(f"suite {n!r}: directory not found, skipping")
            elif not (d / "tasks.jsonl").exists():
                notes.append(f"suite {n!r}: no tasks.jsonl yet, skipping")
            else:
                dirs.append(d)
        return dirs, notes

    if not SUITES_DIR.is_dir():
        return [], [f"no suites/ directory at {SUITES_DIR}"]
    dirs = []
    for d in sorted(SUITES_DIR.iterdir()):
        if not d.is_dir():
            continue
        if d.name == EXAMPLE_SUITE and not include_example:
            continue
        if not (d / "tasks.jsonl").exists():
            notes.append(f"suite {d.name!r}: no tasks.jsonl yet, skipping")
            continue
        dirs.append(d)
    return dirs, notes


def load_jsonl(path: Path) -> tuple[list[dict], list[str]]:
    """Parse a jsonl file; return (records, parse_errors)."""
    records, errors = [], []
    if not path.exists():
        return records, [f"{path}: file not found"]
    for i, line in enumerate(path.read_text().splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as e:
            errors.append(f"{path.name}:{i}: invalid JSON ({e})")
    return records, errors


def load_suite(suite_dir: Path) -> tuple[list[dict], list[dict], list[str]]:
    """Return (tasks, control_pool, errors)."""
    tasks, errors = load_jsonl(suite_dir / "tasks.jsonl")
    pool, pool_errors = [], []
    pool_path = suite_dir / "control_pool.jsonl"
    if pool_path.exists():
        pool, pool_errors = load_jsonl(pool_path)
    elif not all(t.get("control_passage") for t in tasks):
        pool_errors = [f"{suite_dir.name}: no control_pool.jsonl and not "
                       "all tasks carry an inline control_passage"]
    return tasks, pool, errors + pool_errors


def word_count(text: str) -> int:
    return len((text or "").split())


def pick_control(task: dict, pool: list[dict]) -> dict | None:
    """Inline control_passage wins; else the pool passage closest in word
    count to the reference passage (deterministic tie-break by pool id)."""
    if task.get("control_passage"):
        return {"id": "inline", "text": task["control_passage"]}
    if not pool:
        return None
    ref_wc = word_count(task.get("reference_passage", ""))
    return min(pool, key=lambda p: (abs(word_count(p["text"]) - ref_wc), p["id"]))


def passage_for(task: dict, condition: str, pool: list[dict]) -> str | None:
    if condition == "A":
        return None
    if condition == "B":
        return task.get("reference_passage")
    ctrl = pick_control(task, pool)
    return ctrl["text"] if ctrl else None
