import csv, statistics, sys
from score import is_correct

path = sys.argv[1] if len(sys.argv) > 1 else "results/baseline.csv"
kw = {r["question"]: r["keywords"] for r in csv.DictReader(open("eval.csv", encoding="utf-8"))}
seen, data = set(), []
for d in csv.DictReader(open(path, encoding="utf-8")):
    if d["question"] in seen:
        continue
    seen.add(d["question"])
    d["ok"] = int(is_correct(d["answer"], kw[d["question"]]))
    data.append(d)

lat = sorted(int(d["latency_ms"]) for d in data)
print("=== summary:", path, "(deduplicated, rescored) ===")
print("questions:", len(data))
print("accuracy: ", f"{sum(d['ok'] for d in data) / len(data):.1%}")
for cat in ("simple", "complex", "paraphrase"):
    sub = [d for d in data if d["category"] == cat]
    if sub:
        print(f"  {cat:10} {sum(d['ok'] for d in sub)}/{len(sub)} correct")
print("total simulated cost: $", f"{sum(float(d['cost']) for d in data):.4f}")
print("cost per request:     $", f"{statistics.mean(float(d['cost']) for d in data):.6f}")
print("latency p50 / p95 (ms):", lat[len(lat) // 2], "/", lat[int(len(lat) * 0.95)])
