"""Regenerate web/index.html (standalone browser demo) from web/template.html + project data.

    python scripts/build_web_demo.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reviewmemory.data.loader import load_pull_requests  # noqa: E402
from reviewmemory.taxonomy import CATEGORIES, HIDDEN_PROFILE  # noqa: E402


def main() -> None:
    data = {
        "CATEGORIES": CATEGORIES,
        "PROFILE": {k: {"accept": v[0], "reason": v[1]} for k, v in HIDDEN_PROFILE.items()},
        "PRS": load_pull_requests(),
    }
    tpl = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
    out = ROOT / "web" / "index.html"
    out.write_text(tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False)), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
