"""Pick the memory backend from settings."""
from __future__ import annotations

from ..config import DEFAULT_HINDSIGHT_URL, Settings
from .base import MemoryStore
from .local import LocalMemory


def make_memory(settings: Settings) -> tuple[MemoryStore, str]:
    """Return (memory, warning). The warning is empty unless Hindsight failed to start."""
    if settings.use_hindsight:
        try:
            from .hindsight_store import HindsightMemory

            mem = HindsightMemory(
                bank_id=settings.bank_id,
                base_url=settings.hindsight_base_url or DEFAULT_HINDSIGHT_URL,
                api_key=settings.hindsight_api_key,
            )
            return mem, ""
        except Exception as exc:
            return LocalMemory(), f"Could not start Hindsight client ({exc}). Using local memory."
    return LocalMemory(), ""
