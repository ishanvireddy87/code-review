from reviewmemory.config import Settings
from reviewmemory.memory import LocalMemory, make_memory


def test_local_memory_retain_recall():
    m = LocalMemory()
    m.retain("a")
    m.retain("b")
    assert m.recall() == ["a", "b"]


def test_factory_defaults_to_local():
    mem, warning = make_memory(Settings())
    assert mem.kind == "local" and warning == ""


def test_factory_falls_back_when_hindsight_missing(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake(name, *a, **k):
        if name == "hindsight_client":
            raise ImportError("not installed")
        return real_import(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", fake)
    mem, warning = make_memory(Settings(hindsight_api_key="k"))
    assert mem.kind == "local" and "Hindsight" in warning
