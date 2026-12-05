"""OpenAI-compatible chat client + deterministic mock for --dry-run.

Auth (Modal-style proxy):
  - Authorization: Bearer <MODAL_PROXY_TOKEN_ID>.<MODAL_PROXY_TOKEN_SECRET>
  - or a single MODAL_PROXY_TOKEN already in "wk-...:ws-..." or "wk-....ws-..."
    form (used verbatim after "Bearer ").
Key values are never printed.
"""

from __future__ import annotations

import json
import os
import random
import re
import time
from pathlib import Path

import requests

REPO_ROOT = Path(__file__).resolve().parent.parent

THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)

MAX_TRIES = 5


# ---------------------------------------------------------------- .env loading

def load_dotenv(path: Path | None = None) -> dict[str, str]:
    """Tiny .env parser: KEY=VALUE lines, # comments, optional quotes.
    Does not override existing environment variables."""
    path = path or REPO_ROOT / ".env"
    loaded = {}
    if not path.exists():
        return loaded
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        if key and key not in os.environ:
            os.environ[key] = val
        loaded[key] = val
    return loaded


def get_bearer_token() -> str | None:
    single = os.environ.get("MODAL_PROXY_TOKEN")
    if single:
        return single
    tid = os.environ.get("MODAL_PROXY_TOKEN_ID")
    tsec = os.environ.get("MODAL_PROXY_TOKEN_SECRET")
    if tid and tsec:
        return f"{tid}.{tsec}"
    return None


def load_models(path: Path | None = None) -> list[dict]:
    path = path or REPO_ROOT / "config" / "models.json"
    return json.loads(path.read_text())


def load_settings(path: Path | None = None) -> dict:
    path = path or REPO_ROOT / "config" / "settings.json"
    return json.loads(path.read_text())


# ------------------------------------------------------------------- real API

class ApiError(Exception):
    """Non-retryable API error."""

class ApiTimeout(Exception):
    """Request timed out after all retries."""


def strip_think(text: str) -> str:
    return THINK_RE.sub("", text or "").strip()


def chat_completion(base_url: str, model: str, messages: list[dict],
                    settings: dict, token: str | None) -> dict:
    """One chat completion call with retries.

    Returns {"content": stripped, "raw_content": str, "model": str,
             "usage": {...}, "latency_s": float, "status": "ok"}.
    Raises ApiTimeout / ApiError after exhausting retries or on 4xx.
    """
    url = base_url.rstrip("/") + "/v1/chat/completions"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": settings["temperature"],
        "top_p": settings.get("top_p", 1.0),
        "max_tokens": settings["max_tokens"],
    }
    if settings.get("reasoning_effort"):
        payload["reasoning_effort"] = settings["reasoning_effort"]
    timeout = settings.get("timeout_s", 120)
    delay = 1.0
    last_exc: Exception | None = None
    for attempt in range(1, MAX_TRIES + 1):
        t0 = time.monotonic()
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
        except requests.Timeout as e:
            last_exc = e
            if attempt == MAX_TRIES:
                raise ApiTimeout(f"timeout after {MAX_TRIES} tries") from e
            _sleep_with_jitter(delay, None)
            delay *= 2
            continue
        except requests.RequestException as e:
            last_exc = e
            if attempt == MAX_TRIES:
                raise ApiError(f"request failed: {type(e).__name__}") from e
            _sleep_with_jitter(delay, None)
            delay *= 2
            continue
        latency = time.monotonic() - t0
        if resp.status_code == 200:
            data = resp.json()
            choice = (data.get("choices") or [{}])[0]
            msg = choice.get("message") or {}
            raw = msg.get("content") or ""
            reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
            return {
                "content": strip_think(raw),
                "raw_content": raw,
                "model": data.get("model", model),
                "usage": data.get("usage") or {},
                "latency_s": round(latency, 3),
                "status": "ok",
                "finish_reason": choice.get("finish_reason"),
                "reasoning_len": len(reasoning),
            }
        if resp.status_code in (429,) or 500 <= resp.status_code < 600:
            last_exc = ApiError(f"HTTP {resp.status_code}")
            if attempt == MAX_TRIES:
                raise ApiError(f"HTTP {resp.status_code} after {MAX_TRIES} tries")
            _sleep_with_jitter(delay, resp.headers.get("Retry-After"))
            delay *= 2
            continue
        raise ApiError(f"HTTP {resp.status_code}: {resp.text[:200]}")
    raise ApiError(f"failed after {MAX_TRIES} tries: {last_exc}")


def _sleep_with_jitter(delay: float, retry_after: str | None) -> None:
    if retry_after:
        try:
            time.sleep(float(retry_after) + random.uniform(0, 0.5))
            return
        except ValueError:
            pass
    time.sleep(delay + random.uniform(0, delay * 0.5))


# ------------------------------------------------------------------- mock mode

MOCK_GOLD_PROB = {"A": 0.3, "B": 0.8, "C": 0.3}
MOCK_UNPARSEABLE_PROB = 0.05
MOCK_TRUNCATED_PROB = 0.04   # empty content, finish_reason="length"
MOCK_STALE_WRONG_PROB = 0.5  # of wrong answers, emit stale_answer when present


def _gold_letter(task: dict) -> str | None:
    """Resolve a choice task's gold to its option letter."""
    gold = task.get("gold")
    gold_txt = gold[0] if isinstance(gold, list) else gold
    gold_txt = str(gold_txt).strip()
    choices = task.get("choices") or []
    labels = {chr(ord("A") + i) for i in range(len(choices))}
    if len(gold_txt) == 1 and gold_txt.upper() in labels:
        return gold_txt.upper()
    for i, c in enumerate(choices):
        if str(c).strip().lower() == gold_txt.lower():
            return chr(ord("A") + i)
    return None


def mock_completion(task: dict, condition: str, messages: list[dict],
                    seed: int, settings: dict) -> dict:
    """Deterministic fake model: answers gold with prob depending on condition,
    sometimes emits unparseable output. Same args as a real call would need."""
    rng = random.Random(seed)
    t0 = time.monotonic()
    roll = rng.random()
    truncated = False
    if roll < MOCK_TRUNCATED_PROB:
        truncated = True
        raw = ""
    elif roll < MOCK_UNPARSEABLE_PROB:
        raw = "I'm not entirely sure, but let me think about this more carefully."
    elif roll < MOCK_UNPARSEABLE_PROB + MOCK_GOLD_PROB.get(condition, 0.3):
        gold = task.get("gold")
        if task.get("answer_type") == "choice":
            ans = _gold_letter(task) or "A"
        elif isinstance(gold, list):
            ans = str(gold[0])
        else:
            ans = str(gold)
        raw = f"<think>reasoning...</think>Considering the question.\n\nANSWER: {ans}"
    else:
        stale = task.get("stale_answer")
        if stale is not None and rng.random() < MOCK_STALE_WRONG_PROB:
            # emit the memorised-but-outdated answer
            if task.get("answer_type") == "choice":
                ans = str(stale[0] if isinstance(stale, list) else stale)
            elif isinstance(stale, list):
                ans = str(stale[0])
            else:
                ans = str(stale)
        elif task.get("answer_type") == "choice":
            choices = task.get("choices") or ["X"]
            correct = _gold_letter(task)
            wrong_idx = rng.randrange(len(choices))
            ans = chr(ord("A") + wrong_idx)
            if correct and ans == correct:
                ans = chr(ord("A") + (wrong_idx + 1) % len(choices))
        elif task.get("answer_type") == "number":
            try:
                ans = str(float(task["gold"]) + rng.choice([1, -1, 10]) * rng.random() + 1)
            except (TypeError, ValueError):
                ans = "9999"
        else:
            ans = rng.choice(["unknown term", "placeholder answer", "not specified"])
        raw = f"Some brief reasoning.\n\nANSWER: {ans}"
    latency = time.monotonic() - t0 + rng.uniform(0.01, 0.05)
    prompt_tokens = sum(len(m["content"].split()) for m in messages)
    return {
        "content": strip_think(raw),
        "raw_content": raw,
        "model": "mock-model",
        "usage": {"prompt_tokens": prompt_tokens,
                  "completion_tokens": len(raw.split()),
                  "total_tokens": prompt_tokens + len(raw.split())},
        "latency_s": round(latency, 3),
        "status": "ok",
        "finish_reason": "length" if truncated else "stop",
        "reasoning_len": rng.randint(50, 500),
    }
