"""Hindsight (Vectorize) memory backend.

Every review round the feedback log is written with `retain`, and the agent calls
`recall` before the next review. If an API call fails, a local mirror keeps the
demo running and the error is exposed through `last_error`.
"""
from __future__ import annotations

from .base import RECALL_QUERY, MemoryStore


class HindsightMemory(MemoryStore):
    kind = "hindsight"

    def __init__(self, bank_id: str, base_url: str, api_key: str = "") -> None:
        from hindsight_client import Hindsight  # pip install hindsight-client

        kwargs = {"base_url": base_url}
        if api_key:
            kwargs["api_key"] = api_key
        self.client = Hindsight(**kwargs)
        self.bank_id = bank_id
        self.mirror: list[str] = []
        self.last_error = ""

    def retain(self, text: str) -> None:
        self.mirror.append(text)
        try:
            self.client.retain(bank_id=self.bank_id, content=text)
            self.last_error = ""
        except Exception as exc:
            self.last_error = f"retain failed: {exc}"

    def recall(self, query: str = RECALL_QUERY) -> list[str]:
        try:
            res = self.client.recall(bank_id=self.bank_id, query=query)
            items = getattr(res, "results", res)
            self.last_error = ""
            return [getattr(r, "text", str(r)) for r in items]
        except Exception as exc:
            self.last_error = f"recall failed (using local mirror): {exc}"
            return list(self.mirror)
