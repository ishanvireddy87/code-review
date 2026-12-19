"""Groq chat client (OpenAI-compatible endpoint) with retries and JSON parsing."""
from __future__ import annotations

import json
import re
import time

import requests

from .config import Settings
from .taxonomy import CATEGORIES

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def groq_chat(messages: list[dict], settings: Settings, retries: int = 3) -> str:
    """Call Groq, retrying with backoff on network errors or API failures."""
    last: Exception | None = None
    for attempt in range(retries):
        try:
            r = requests.post(
                GROQ_URL,
                headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                json={
                    "model": settings.groq_model,
                    "messages": messages,
                    "temperature": 0.2,
                    "max_tokens": 2000,
                },
                timeout=60,
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"] or ""
        except Exception as exc:
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Groq failed after {retries} attempts: {last}")


def parse_json_list(text: str) -> list[dict]:
    """Extract the review comments from model output, tolerating code fences and prose."""
    text = re.sub(r"```(?:json)?", "", text).strip()
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end == -1:
        raise ValueError("no JSON array found")
    data = json.loads(text[start : end + 1])
    out = []
    for item in data:
        if isinstance(item, dict) and "comment" in item:
            cat = item.get("category", "other")
            out.append(
                {
                    "category": cat if cat in CATEGORIES else "other",
                    "line": int(item.get("line", 0) or 0),
                    "comment": str(item["comment"]),
                }
            )
    return out
