import pytest
from app import cache, pipeline
from app.rag import client

TEST_COLLECTION = "cache_test_pipeline"
CHUNKS = [{"doc": "mars", "text": "Mars is the fourth planet from the Sun."}]
IDK = "I don't know based on the provided documents."


def fake_result(answer, cost):
    return {"answer": answer, "model": "fake", "tokens_in": 10, "tokens_out": 5, "cost": cost}


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.setattr(cache, "CACHE_COLLECTION", TEST_COLLECTION)
    monkeypatch.setattr(cache, "CACHE_THRESHOLD", 0.90)
    monkeypatch.setattr(cache, "CORPUS_VERSION", 1)
    monkeypatch.setattr(cache, "CACHE_TTL_S", 3600)
    monkeypatch.setattr(pipeline, "retrieve", lambda vec: (CHUNKS, [0.9]))
    monkeypatch.setattr(pipeline, "log_request", lambda *a, **k: None)
    if client.collection_exists(TEST_COLLECTION):
        client.delete_collection(TEST_COLLECTION)
    yield
    if client.collection_exists(TEST_COLLECTION):
        client.delete_collection(TEST_COLLECTION)


def test_repeat_is_served_from_cache(monkeypatch):
    calls = []

    def fake(q, chunks, model):
        calls.append(model)
        return fake_result("Mars is the fourth planet [1].", 0.001)

    monkeypatch.setattr(pipeline, "generate", fake)
    first = pipeline.answer("What is Mars?")
    second = pipeline.answer("What is Mars?")
    assert not first["cache_hit"] and second["cache_hit"]
    assert second["cost"] == 0.0
    assert len(calls) == 1


def test_dont_know_answers_are_never_cached(monkeypatch):
    monkeypatch.setattr(pipeline, "generate", lambda q, c, m: fake_result(IDK, 0.001))
    pipeline.answer("What is Mars?")
    pipeline.answer("What is Mars?")
    assert client.count(TEST_COLLECTION).count == 0


def test_errors_are_not_cached(monkeypatch):
    def boom(q, chunks, model):
        raise RuntimeError("model down")

    monkeypatch.setattr(pipeline, "generate", boom)
    with pytest.raises(RuntimeError):
        pipeline.answer("What is Mars?")
    assert client.count(TEST_COLLECTION).count == 0


def test_weak_small_answer_escalates_and_pays_for_both(monkeypatch):
    def fake(q, chunks, model):
        if model == pipeline.SMALL_MODEL:
            return fake_result(IDK, 0.001)
        return fake_result("Mars is the fourth planet [1].", 0.002)

    monkeypatch.setattr(pipeline, "generate", fake)
    out = pipeline.answer("What is Mars?")
    assert out["route"] == "escalated"
    assert out["cost"] == pytest.approx(0.003)
