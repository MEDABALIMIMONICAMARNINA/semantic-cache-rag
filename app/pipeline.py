import os, time
from app import cache
from app.config import LARGE_MODEL, SMALL_MODEL
from app.llm import generate
from app.logdb import log_request
from app.rag import embed, retrieve
from app.router import classify, needs_escalation

ROUTER_ON = os.getenv("ROUTER", "on") == "on"


def answer(query: str) -> dict:
    t0 = time.perf_counter()
    cvec = embed(cache.normalize(query))
    hit, cscore = cache.lookup(cvec, query)
    if hit:
        ms = round((time.perf_counter() - t0) * 1000)
        log_request(query, "cache", "cache", 0, 0, 0.0, ms, 1, cscore)
        return {"answer": hit["answer"], "model": "cache", "route": "cache", "tokens_in": 0,
                "tokens_out": 0, "cost": 0.0, "sources": hit["sources"], "latency_ms": ms,
                "cache_hit": True, "cache_score": cscore}

    chunks, scores = retrieve(embed(query))           # same retrieval as the baseline
    route = classify(query, scores) if ROUTER_ON else "complex"
    out = generate(query, chunks, SMALL_MODEL if route == "simple" else LARGE_MODEL)
    if route == "simple" and needs_escalation(out["answer"]):
        big = generate(query, chunks, LARGE_MODEL)
        big["tokens_in"] += out["tokens_in"]; big["tokens_out"] += out["tokens_out"]
        big["cost"] += out["cost"]                    # the failed small attempt was still paid for
        out, route = big, "escalated"

    out["route"] = route
    out["sources"] = sorted({c["doc"] for c in chunks})
    out["latency_ms"] = round((time.perf_counter() - t0) * 1000)
    out["cache_hit"], out["cache_score"] = False, cscore
    if cache.cacheable(out):
        cache.store(cvec, query, out)
    log_request(query, route, out["model"], out["tokens_in"], out["tokens_out"],
                out["cost"], out["latency_ms"], 0, cscore)
    return out
