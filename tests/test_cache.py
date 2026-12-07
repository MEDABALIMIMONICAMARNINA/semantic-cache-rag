import pytest
from app import cache
from app.rag import client, embed

TEST_COLLECTION = "cache_test"
Q = "Who was the first human in space?"


@pytest.fixture(autouse=True)
def isolated_cache(monkeypatch):
    monkeypatch.setattr(cache, "CACHE_COLLECTION", TEST_COLLECTION)
    monkeypatch.setattr(cache, "CACHE_THRESHOLD", 0.90)
    monkeypatch.setattr(cache, "CORPUS_VERSION", 1)
    monkeypatch.setattr(cache, "CACHE_TTL_S", 3600)
    monkeypatch.setattr(cache, "ENTITY_GUARD", True)
    if client.collection_exists(TEST_COLLECTION):
        client.delete_collection(TEST_COLLECTION)
    yield
    if client.collection_exists(TEST_COLLECTION):
        client.delete_collection(TEST_COLLECTION)


def vec(q):
    return embed(cache.normalize(q))


def put(q, answer="Yuri Gagarin was the first human in space [1]."):
    cache.store(vec(q), q, {"answer": answer, "sources": ["yuri_gagarin"]})


def test_exact_repeat_hits():
    put(Q)
    hit, score = cache.lookup(vec(Q), Q)
    assert hit is not None and score > 0.99


def test_punctuation_only_difference_still_hits():
    put(Q)
    q = "Who was the first human in space"
    hit, _ = cache.lookup(vec(q), q)
    assert hit is not None


def test_near_miss_blocked_by_entity_guard(monkeypatch):
    monkeypatch.setattr(cache, "CACHE_THRESHOLD", 0.5)      # similarity alone would accept it
    put("When did Apollo 11 land on the Moon?")
    q = "When did Apollo 13 land on the Moon?"
    hit, _ = cache.lookup(vec(q), q)
    assert hit is None
    monkeypatch.setattr(cache, "ENTITY_GUARD", False)
    hit, _ = cache.lookup(vec(q), q)
    assert hit is not None          # without the guard, the wrong answer would be served


def test_new_corpus_version_invalidates(monkeypatch):
    put(Q)
    monkeypatch.setattr(cache, "CORPUS_VERSION", 2)
    hit, _ = cache.lookup(vec(Q), Q)
    assert hit is None


def test_expired_entries_are_not_served(monkeypatch):
    put(Q)
    monkeypatch.setattr(cache, "CACHE_TTL_S", -5)
    hit, _ = cache.lookup(vec(Q), Q)
    assert hit is None


@pytest.mark.parametrize("answer,expected", [
    ("I don't know based on the provided documents.", False),
    ("[1]", False),
    ("[1] [2]", False),
    ("", False),
    ("Yuri Gagarin was the first human in space [1].", True),
])
def test_cacheable(answer, expected):
    assert cache.cacheable({"answer": answer}) is expected
