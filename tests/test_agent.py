from reviewmemory.agent import review
from reviewmemory.feedback import feedback_text
from reviewmemory.llm import parse_json_list


def test_without_memory_reports_everything(prs, settings):
    comments, note = review(prs[0], [], False, settings)
    assert len(comments) == len(prs[0]["issues"]) and note == ""


def test_memory_suppresses_rejected_categories(prs, settings):
    rejected = {"category": "formatting", "comment": "x", "accepted": False, "reason": "black"}
    mem = [feedback_text("old PR", [rejected])]
    comments, _ = review(prs[0], mem, True, settings)
    assert all(c["category"] != "formatting" for c in comments)
    assert len(comments) < len(prs[0]["issues"])


def test_memory_marks_learned_preferences(prs, settings):
    accepted = {"category": "missing_tests", "comment": "x", "accepted": True, "reason": "yes"}
    comments, _ = review(prs[0], [feedback_text("old", [accepted])], True, settings)
    assert any(c.get("learned") for c in comments if c["category"] == "missing_tests")


def test_custom_diff_without_llm_explains(settings):
    comments, note = review({"title": "t", "filename": "f.py", "diff": "+x", "issues": None}, [], False, settings)
    assert comments == [] and "Groq" in note


def test_parse_json_list_handles_fences_and_unknown_categories():
    raw = 'Sure!\n```json\n[{"category":"nope","line":"3","comment":"hi"},{"foo":1}]\n```'
    assert parse_json_list(raw) == [{"category": "other", "line": 3, "comment": "hi"}]
