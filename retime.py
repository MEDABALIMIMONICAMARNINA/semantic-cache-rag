import csv, statistics, time
from app.config import LARGE_MODEL, SMALL_MODEL
from app.llm import generate
from app.rag import answer as plain, embed, retrieve
from app.router import classify, needs_escalation

rows = list(csv.DictReader(open("eval.csv", encoding="utf-8")))[::4]
for m in (SMALL_MODEL, LARGE_MODEL):                      # warm both models first
    generate("hi", [{"doc": "x", "text": "warm up"}], m)


def routed(q):
    chunks, scores = retrieve(embed(q))
    route = classify(q, scores)
    out = generate(q, chunks, SMALL_MODEL if route == "simple" else LARGE_MODEL)
    if route == "simple" and needs_escalation(out["answer"]):
        generate(q, chunks, LARGE_MODEL)


base_t, new_t = [], []
for r in rows:
    q = r["question"]
    base_t.append(plain(q, LARGE_MODEL)["latency_ms"])
    t = time.perf_counter(); routed(q); new_t.append((time.perf_counter() - t) * 1000)
    print(f"{len(base_t)}/{len(rows)}  baseline {base_t[-1]:.0f} ms   routed {new_t[-1]:.0f} ms")

print(f"\nn = {len(rows)} questions, models warm, machine idle")
print(f"baseline  median {statistics.median(base_t):.0f} ms   mean {statistics.mean(base_t):.0f} ms")
print(f"routed    median {statistics.median(new_t):.0f} ms   mean {statistics.mean(new_t):.0f} ms")
