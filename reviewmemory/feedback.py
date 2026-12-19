"""Turn review feedback into memory text, and memories back into learned rules."""
from __future__ import annotations

import re

from .config import Settings
from .llm import groq_chat
from .taxonomy import CATEGORIES

TAG_RE = re.compile(r"\[category=(\w+)\]\s*\[verdict=(ACCEPTED|REJECTED)\]")


def feedback_text(title: str, results: list[dict]) -> str:
    """Serialise one review round (comment + verdict + reason) for `memory.retain`."""
    lines = [f"Code review feedback log for pull request '{title}'. The reviewer reacted to each review comment:"]
    for c in results:
        verdict = "ACCEPTED" if c["accepted"] else "REJECTED"
        reason = f" Reason: {c['reason']}" if c.get("reason") else ""
        lines.append(
            f"- The comment about {CATEGORIES.get(c['category'], c['category'])} "
            f"('{c['comment']}') was {verdict}.{reason} [category={c['category']}] [verdict={verdict}]"
        )
    return "\n".join(lines)


def stats_from(memories: list[str]) -> dict[str, list[int]]:
    """category -> [accepted, rejected], parsed from tagged feedback memories."""
    stats: dict[str, list[int]] = {}
    for m in memories:
        for cat, verdict in TAG_RE.findall(m):
            s = stats.setdefault(cat, [0, 0])
            s[0 if verdict == "ACCEPTED" else 1] += 1
    return stats


def learned_rules(memories: list[str], settings: Settings) -> str:
    """Human-readable 'what I've learned about this team' summary (markdown)."""
    if not memories:
        return ""
    stats = stats_from(memories)
    if stats:
        wants, ignores, mixed = [], [], []
        for cat, (a, r) in sorted(stats.items()):
            line = f"{CATEGORIES.get(cat, cat)} ({a} accepted / {r} rejected)"
            (wants if a > r else ignores if r > a else mixed).append(line)
        parts: list[str] = []
        if wants:
            parts += ["**✅ This team wants comments about:**"] + [f"- {x}" for x in wants]
        if ignores:
            parts += ["", "**🚫 This team rejects comments about:**"] + [f"- {x}" for x in ignores]
        if mixed:
            parts += ["", "**❔ Still unclear:**"] + [f"- {x}" for x in mixed]
        return "\n".join(parts)
    if settings.use_llm:  # memories were rewritten by Hindsight, let the LLM summarise
        try:
            return groq_chat(
                [
                    {
                        "role": "system",
                        "content": "Summarise these code-review memories into at most 6 short bullet "
                        "rules describing what this team wants and what it rejects.",
                    },
                    {"role": "user", "content": "\n".join(memories)[:6000]},
                ],
                settings,
            )
        except Exception:
            pass
    return "\n".join(f"- {m[:200]}" for m in memories[:8])


def acceptance_rate(results: list[dict]) -> float | None:
    """Percentage of comments accepted, or None if there were no comments."""
    if not results:
        return None
    return round(100 * sum(c["accepted"] for c in results) / len(results), 1)
