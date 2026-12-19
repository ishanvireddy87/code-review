"""Headless smoke test of the Streamlit UI (demo mode, local memory)."""
from pathlib import Path

import pytest

st_testing = pytest.importorskip("streamlit.testing.v1")

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_app_runs_full_simulation(monkeypatch):
    for k in ("HINDSIGHT_API_KEY", "HINDSIGHT_BASE_URL", "GROQ_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    at = st_testing.AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    at.button(key="run_next").click().run()
    at.button(key="run_all").click().run()
    assert not at.exception
    assert len(at.session_state["steps"]) == 8
    at.button(key="reset").click().run()
    assert not at.exception and len(at.session_state["steps"]) == 0
