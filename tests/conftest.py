import pytest

from reviewmemory.config import Settings
from reviewmemory.data.loader import load_pull_requests
from reviewmemory.memory import LocalMemory


@pytest.fixture
def settings():
    return Settings(force_demo=True)  # never touch the network in tests


@pytest.fixture
def prs():
    return load_pull_requests()


@pytest.fixture
def memory():
    return LocalMemory()
