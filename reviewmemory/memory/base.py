"""Memory interface used by the agent."""
from __future__ import annotations

from abc import ABC, abstractmethod

RECALL_QUERY = (
    "Which kinds of code review comments does this team accept or reject, "
    "and what reasons did the reviewers give?"
)


class MemoryStore(ABC):
    kind: str = "abstract"
    last_error: str = ""

    @abstractmethod
    def retain(self, text: str) -> None:
        """Store one piece of feedback."""

    @abstractmethod
    def recall(self, query: str = RECALL_QUERY) -> list[str]:
        """Return memories relevant to the query."""
