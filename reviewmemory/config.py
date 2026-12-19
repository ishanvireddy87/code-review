"""Runtime settings, loaded from environment variables (or a .env file)."""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field

try:  # optional dependency
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

DEFAULT_MODEL = "openai/gpt-oss-120b"
DEFAULT_HINDSIGHT_URL = "https://api.hindsight.vectorize.io"


@dataclass
class Settings:
    hindsight_api_key: str = ""
    hindsight_base_url: str = ""
    groq_api_key: str = ""
    groq_model: str = DEFAULT_MODEL
    force_demo: bool = False  # never call the LLM, use the rule-based reviewer
    run_baseline: bool = True  # also run a memory-off review for comparison
    run_id: int = field(default_factory=lambda: int(time.time()))

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            hindsight_api_key=os.getenv("HINDSIGHT_API_KEY", ""),
            hindsight_base_url=os.getenv("HINDSIGHT_BASE_URL", ""),
            groq_api_key=os.getenv("GROQ_API_KEY", ""),
            groq_model=os.getenv("GROQ_MODEL", DEFAULT_MODEL),
        )

    @property
    def use_llm(self) -> bool:
        return bool(self.groq_api_key) and not self.force_demo

    @property
    def use_hindsight(self) -> bool:
        return bool(self.hindsight_api_key or self.hindsight_base_url)

    @property
    def bank_id(self) -> str:
        return f"reviewmemory-{self.run_id}"
