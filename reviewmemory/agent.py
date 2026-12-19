"""The review agent: recalled memories in, review comments out."""
from __future__ import annotations

from .config import Settings
from .feedback import stats_from
from .llm import groq_chat, parse_json_list
from .taxonomy import CATEGORIES


def _llm_prompts(pr: dict, memories: list[str], use_memory: bool) -> tuple[str, str]:
    system = (
        "You are ReviewMemory, a code review agent. Review the pull request diff and return "
        "ONLY a JSON array, no prose and no markdown. Each item must be "
        '{"category": <one of the categories>, "line": <int>, "comment": <one short sentence>}. '
        "Categories:\n"
        + "\n".join(f"- {k}: {v}" for k, v in CATEGORIES.items())
        + "\nReturn at most 8 comments."
    )
    user = f"File: {pr['filename']}\nDiff:\n{pr['diff']}"
    if use_memory and memories:
        user += (
            "\n\nMEMORIES of past feedback from this team's reviewers. Use them: do NOT raise "
            "comment categories the team rejected, prioritise categories they accepted, and "
            "only mention an unseen category if it is a real bug.\n"
            + "\n".join(f"- {m}" for m in memories)[:7000]
        )
    return system, user


def _review_with_llm(pr: dict, memories: list[str], use_memory: bool, settings: Settings) -> list[dict]:
    system, user = _llm_prompts(pr, memories, use_memory)
    raw = groq_chat([{"role": "system", "content": system}, {"role": "user", "content": user}], settings)
    try:
        comments = parse_json_list(raw)
    except Exception:  # one repair pass for malformed output
        raw = groq_chat(
            [
                {"role": "system", "content": "Convert the text to a valid JSON array only."},
                {"role": "user", "content": raw},
            ],
            settings,
        )
        comments = parse_json_list(raw)
    stats = stats_from(memories) if use_memory else {}
    for c in comments:
        a, r = stats.get(c["category"], [0, 0])
        c["learned"] = use_memory and a > r
    return comments


def _review_rule_based(pr: dict, memories: list[str], use_memory: bool) -> list[dict]:
    """Demo reviewer: uses the PR's known issues, filtered by what memory says."""
    stats = stats_from(memories) if use_memory else {}
    comments = []
    for issue in pr.get("issues") or []:
        a, r = stats.get(issue["category"], [0, 0])
        if use_memory and r > a:  # team rejected this kind of comment before -> stay quiet
            continue
        comments.append({**issue, "learned": use_memory and a > r})
    return comments


def review(pr: dict, memories: list[str], use_memory: bool, settings: Settings) -> tuple[list[dict], str]:
    """Review a PR. Returns (comments, note); note is non-empty if a fallback was used."""
    note = ""
    if settings.use_llm:
        try:
            return _review_with_llm(pr, memories, use_memory, settings), note
        except Exception as exc:
            note = f"LLM unavailable ({exc}); used demo reviewer."
    if not pr.get("issues"):
        return [], note or "Custom diffs need a Groq API key."
    return _review_rule_based(pr, memories, use_memory), note
