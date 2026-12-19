"""Load the synthetic pull requests."""
from __future__ import annotations

import json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("pull_requests.json")


def load_pull_requests() -> list[dict]:
    with DATA_FILE.open(encoding="utf-8") as f:
        return json.load(f)
