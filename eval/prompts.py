"""Fixed prompt template shared by every model and condition.

The ONLY difference between conditions B and C is the passage text itself:
both are labeled "Reference notes:" identically. Condition A has no passage.
"""

SYSTEM_PROMPT = "You are a knowledgeable assistant. Answer the question."

PASSAGE_LABEL = "Reference notes:"

_FORMAT_HINTS = {
    "choice": "a single letter (e.g. A)",
    "number": "a number only, no units",
    "exact": "the exact term",
    "set": "a comma-separated list",
}

# "A" = no passage, "B" = reference_passage, "C" = control/unrelated passage
CONDITIONS = ("A", "B", "C")


def format_hint(answer_type: str) -> str:
    return _FORMAT_HINTS.get(answer_type, _FORMAT_HINTS["exact"])


def build_user_prompt(task: dict, passage: str | None) -> str:
    """Build the user message for one task under one condition.

    task: parsed line from tasks.jsonl
    passage: the passage text for B/C, or None for condition A.
    """
    body = task["question"].strip()
    choices = task.get("choices") or []
    if task.get("answer_type") == "choice" and choices:
        lines = [f"{chr(ord('A') + i)}) {c}" for i, c in enumerate(choices)]
        body += "\n\n" + "\n".join(lines)
    prompt = ""
    if passage:
        prompt = f"{PASSAGE_LABEL}\n{passage}\n\n"
    prompt += body + (
        "\n\nThink briefly if needed, then give your final answer on the last "
        "line exactly as: ANSWER: <answer>"
        f" ({format_hint(task.get('answer_type', 'exact'))})"
    )
    return prompt


def build_messages(task: dict, condition: str, passage: str | None) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_user_prompt(task, passage)},
    ]
