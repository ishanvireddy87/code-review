from reviewmemory.feedback import acceptance_rate, feedback_text, learned_rules, stats_from


def _res(cat, accepted):
    return {"category": cat, "comment": "x", "accepted": accepted, "reason": "because"}


def test_feedback_roundtrip():
    text = feedback_text("PR", [_res("formatting", False), _res("missing_tests", True)])
    assert stats_from([text]) == {"formatting": [0, 1], "missing_tests": [1, 0]}


def test_acceptance_rate():
    assert acceptance_rate([]) is None
    assert acceptance_rate([_res("a", True), _res("b", False)]) == 50.0


def test_learned_rules_sections(settings):
    mem = [feedback_text("PR", [_res("formatting", False), _res("missing_tests", True)])]
    text = learned_rules(mem, settings)
    assert "wants" in text and "rejects" in text
    assert learned_rules([], settings) == ""
