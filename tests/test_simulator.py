from reviewmemory.simulator import react, run_simulation, simulate_reviewer


def test_hidden_profile_reactions():
    assert simulate_reviewer({"category": "missing_tests"})[0] is True
    assert simulate_reviewer({"category": "formatting"})[0] is False
    assert simulate_reviewer({"category": "unknown"})[0] is False
    assert react([{"category": "debug_prints", "comment": "c"}])[0]["accepted"] is True


def test_learning_curve_improves_and_comments_shrink(prs, settings, memory):
    steps = run_simulation(prs, memory, settings)
    assert len(steps) == len(prs)
    assert steps[-1].with_memory_rate > steps[0].with_memory_rate
    assert steps[-1].with_memory_rate >= 90
    assert len(steps[-1].results) < len(steps[-1].baseline)
    # the baseline (no memory) never learns
    assert max(s.baseline_rate for s in steps) < 70


def test_first_pr_equals_baseline(prs, settings, memory):
    first = run_simulation(prs[:1], memory, settings)[0]
    assert first.with_memory_rate == first.baseline_rate


def test_feedback_is_retained(prs, settings, memory):
    run_simulation(prs[:2], memory, settings)
    assert len(memory.recall()) == 2
