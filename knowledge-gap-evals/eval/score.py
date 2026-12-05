"""Answer parsing and scoring.

Parse the last 'ANSWER:' line (case-insensitive). If none, the response is
unparseable. Unparseable counts as wrong but is tracked separately.
"""

from __future__ import annotations

import re
import string
import unicodedata

_ANSWER_RE = re.compile(r"\bANSWER\b\s*:", re.IGNORECASE)

_STRIP_CHARS = string.whitespace + string.punctuation
_MD_BOLD_RE = re.compile(r"\*\*|\*")


def _clean_answer_value(v: str) -> str:
    """Strip whitespace and surrounding markdown emphasis/backticks."""
    prev = None
    while v != prev:
        prev = v
        v = v.strip().strip("*_`#").strip()
    return v


def parse_answer(response_text: str) -> str | None:
    """Return the answer string after the last 'ANSWER:' marker, or None.

    Tolerates markdown wrapping: `**ANSWER: x**`, `**ANSWER:** x`,
    `ANSWER: **B**`, `> ANSWER: x`, `# ANSWER: x`, `` `ANSWER: x` ``,
    any case. Last occurrence wins.
    """
    found = None
    for line in response_text.splitlines():
        # search (not match) so leading wrappers like **, >, #, ` are skipped
        matches = list(_ANSWER_RE.finditer(line))
        if matches:
            found = _clean_answer_value(line[matches[-1].end():])
    return found


def normalize(text) -> str:
    """Unicode NFC, casefold, strip markdown bold/quotes/punct/whitespace,
    collapse internal whitespace, hyphens -> space."""
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    s = unicodedata.normalize("NFC", text)
    s = _MD_BOLD_RE.sub("", s)
    s = s.casefold()
    # strip surrounding quotes/punctuation/whitespace repeatedly
    s = s.strip(_STRIP_CHARS)
    s = s.strip(_STRIP_CHARS)
    s = s.replace("-", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _norm_list(gold) -> list[str]:
    if isinstance(gold, (list, tuple)):
        return [normalize(g) for g in gold]
    return [normalize(gold)]


def score_choice(parsed: str, task: dict) -> bool:
    choices = task.get("choices") or []
    labels = {chr(ord("A") + i) for i in range(len(choices))}
    m = re.search(r"\b([A-Za-z])\b", parsed.strip())
    if not m:
        # also accept bare letter possibly with trailing punctuation
        m2 = re.match(r"^\s*\(?([A-Za-z])", parsed)
        letter = m2.group(1).upper() if m2 else None
    else:
        letter = m.group(1).upper()

    gold = task.get("gold")
    gold_norms = _norm_list(gold)

    if letter and letter in labels:
        # gold may be the option text or the letter itself
        if isinstance(gold, str) and len(gold.strip()) == 1 \
                and gold.strip().upper() in labels:
            return letter == gold.strip().upper()
        idx = ord(letter) - ord("A")
        return normalize(choices[idx]) in gold_norms

    # fallback: model answered with the option text instead of a letter
    pn = normalize(parsed)
    for c in choices:
        if normalize(c) == pn and pn in gold_norms:
            return True
    return False


_NUM_RE = re.compile(r"-?\$?\s*(\d[\d,]*\.?\d*)\s*%?")
_NUM_RE2 = re.compile(r"-?\$?\s*(\d*\.?\d+)\s*%?")


def _first_number(text: str) -> float | None:
    for rx in (_NUM_RE, _NUM_RE2):
        m = rx.search(text)
        if m:
            try:
                return float(m.group(1).replace(",", ""))
            except ValueError:
                continue
    return None


def score_number(parsed: str, task: dict) -> bool:
    n = _first_number(parsed)
    if n is None:
        return False
    try:
        gold = float(task["gold"])
    except (KeyError, TypeError, ValueError):
        return False
    tol = task.get("tolerance")
    if tol is None:
        tol = 0.0
    if tol == 0:
        return abs(n - gold) <= 1e-9
    return abs(n - gold) <= float(tol)


def score_exact(parsed: str, task: dict) -> bool:
    return normalize(parsed) in _norm_list(task.get("gold"))


_SET_SPLIT_RE = re.compile(r"[,;]|\band\b", re.IGNORECASE)


def _to_set(parsed: str) -> set[str]:
    parts = _SET_SPLIT_RE.split(parsed)
    return {normalize(p) for p in parts if normalize(p)}


def score_set(parsed: str, task: dict) -> bool:
    gold = task.get("gold")
    gold_items = gold if isinstance(gold, (list, tuple)) else [gold]
    gold_set = {normalize(g) for g in gold_items if normalize(g)}
    return _to_set(parsed) == gold_set


_SCORERS = {
    "choice": score_choice,
    "number": score_number,
    "exact": score_exact,
    "set": score_set,
}


def _matches_gold(parsed: str, task: dict, gold) -> bool:
    """Score `parsed` against an arbitrary gold value using the task's
    answer_type rules (same normalization/tolerance as the real gold)."""
    tmp = dict(task)
    tmp["gold"] = gold
    scorer = _SCORERS.get(task.get("answer_type", "exact"), score_exact)
    return bool(scorer(parsed, tmp))


def score_response(response_text: str, task: dict) -> dict:
    """Score one raw model response.

    Returns {"parsed", "correct", "parseable", "wrong_kind"}.
    wrong_kind is "stale" when a wrong parseable answer matches the task's
    stale_answer, "other_wrong" otherwise, None when correct or unparseable.
    """
    parsed = parse_answer(response_text)
    if parsed is None:
        return {"parsed": None, "correct": False, "parseable": False,
                "wrong_kind": None}
    correct = _matches_gold(parsed, task, task.get("gold"))
    wrong_kind = None
    if not correct and "stale_answer" in task:
        if _matches_gold(parsed, task, task["stale_answer"]):
            wrong_kind = "stale"
        else:
            wrong_kind = "other_wrong"
    elif not correct:
        wrong_kind = "other_wrong"
    return {"parsed": parsed, "correct": correct, "parseable": True,
            "wrong_kind": wrong_kind}
