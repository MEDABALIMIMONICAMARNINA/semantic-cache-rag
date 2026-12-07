from app.router import classify, needs_escalation


def test_valid_route_for_edge_cases():
    for q in ["", "   ", "a", "?" * 50, "word " * 500]:
        assert classify(q) in ("simple", "complex")


def test_simple_lookup_is_simple():
    assert classify("What is Mars?") == "simple"


def test_reasoning_question_is_complex():
    assert classify("Why did Apollo 13 not land on the Moon?") == "complex"


def test_superlative_question_is_complex():
    assert classify("Who was the first human in space?") == "complex"


def test_weak_retrieval_goes_to_large_model():
    assert classify("What is Mars?", scores=[0.1, 0.1]) == "complex"


def test_escalation_rules():
    assert needs_escalation("")
    assert needs_escalation("I don't know based on the provided documents.")
    assert not needs_escalation("Yuri Gagarin was the first human in space [2].")
