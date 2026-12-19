"""In-process memory, used when Hindsight is not configured (and in tests)."""
from __future__ import annotations

from .base import RECALL_QUERY, MemoryStore


class LocalMemory(MemoryStore):
    kind = "local"

    def __init__(self) -> None:
        self.items: list[str] = []
        self.last_error = ""

    def retain(self, text: str) -> None:
        self.items.append(text)

    def recall(self, query: str = RECALL_QUERY) -> list[str]:
        return list(self.items)
