import re, time, uuid
from qdrant_client import models as qm
from app.config import (CACHE_COLLECTION, CACHE_THRESHOLD, CACHE_TTL_S, CORPUS_VERSION,
                        ENTITY_GUARD)
from app.rag import client

STARTERS = {"what", "who", "which", "when", "where", "why", "how", "tell", "describe", "explain",
            "can", "could", "name", "is", "are", "was", "were", "did", "does", "do", "list",
            "give", "in", "on", "the"}


def normalize(q: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", "", q.lower())).strip()


def signature(q: str) -> frozenset:
    """Numbers and capitalised words that must match for two queries to share an answer."""
    words = re.findall(r"[A-Za-z0-9]+", q)
    return frozenset(w.lower() for w in words
                     if (w[0].isdigit() or w[0].isupper()) and w.lower() not in STARTERS)


def ensure():
    if not client.collection_exists(CACHE_COLLECTION):
        client.create_collection(CACHE_COLLECTION,
                                 vectors_config=qm.VectorParams(size=384, distance=qm.Distance.COSINE))


def lookup(vec, query: str = ""):
    """Return (payload or None, best_score or None). Only current-version, unexpired entries count."""
    ensure()
    res = client.query_points(CACHE_COLLECTION, query=vec, limit=1, query_filter=qm.Filter(must=[
        qm.FieldCondition(key="corpus_version", match=qm.MatchValue(value=CORPUS_VERSION)),
        qm.FieldCondition(key="ts", range=qm.Range(gte=time.time() - CACHE_TTL_S)),
    ]))
    if not res.points:
        return None, None
    best = res.points[0]
    if best.score < CACHE_THRESHOLD:
        return None, best.score
    if ENTITY_GUARD and signature(query) != signature(best.payload["query"]):
        return None, best.score
    return best.payload, best.score


def cacheable(result: dict) -> bool:
    a = result["answer"].strip()
    if len(a) < 15 or "i don't know" in a.lower():
        return False
    return not re.fullmatch(r"(\[\d+\]\s*)+", a)


def store(vec, query: str, result: dict):
    ensure()
    client.upsert(CACHE_COLLECTION, points=[qm.PointStruct(
        id=str(uuid.uuid4()), vector=vec,
        payload={"query": query, "answer": result["answer"], "sources": result["sources"],
                 "corpus_version": CORPUS_VERSION, "ts": time.time()})])
