"""Simulated human reviewer and the step that ties recall -> review -> feedback -> retain."""
from __future__ import annotations

from dataclasses import dataclass, field

from .agent import review
from .config import Settings
from .feedback import acceptance_rate, feedback_text
from .memory.base import MemoryStore
from .taxonomy import HIDDEN_PROFILE


def simulate_reviewer(comment: dict) -> tuple[bool, str]:
    """Return (accepted, reason) according to the hidden team profile."""
    return HIDDEN_PROFILE.get(comment["category"], (False, "Not a priority for this team."))


def react(comments: list[dict]) -> list[dict]:
    out = []
    for c in comments:
        ok, why = simulate_reviewer(c)
        out.append({**c, "accepted": ok, "reason": why})
    return out


@dataclass
class StepResult:
    index: int
    pr: dict
    results: list[dict]
    baseline: list[dict] | None = None
    note: str = ""

    @property
    def title(self) -> str:
        return self.pr["title"]

    @property
    def with_memory_rate(self) -> float | None:
        return acceptance_rate(self.results)

    @property
    def baseline_rate(self) -> float | None:
        return acceptance_rate(self.baseline) if self.baseline is not None else None


def run_step(
    index: int,
    pr: dict,
    memory: MemoryStore,
    settings: Settings,
    baseline_cache: dict[int, list[dict]] | None = None,
) -> StepResult:
    """One pull request: recall -> review -> simulated feedback -> retain."""
    memories = memory.recall()
    comments, note = review(pr, memories, True, settings)
    results = react(comments)

    baseline = None
    if settings.run_baseline:
        cache = baseline_cache if baseline_cache is not None else {}
        if index not in cache:
            base, _ = review(pr, [], False, settings)
            cache[index] = react(base)
        baseline = cache[index]

    if results:
        memory.retain(feedback_text(pr["title"], results))
    return StepResult(index=index, pr=pr, results=results, baseline=baseline, note=note)


def run_simulation(prs: list[dict], memory: MemoryStore, settings: Settings) -> list[StepResult]:
    cache: dict[int, list[dict]] = {}
    return [run_step(i, pr, memory, settings, cache) for i, pr in enumerate(prs)]
