import csv, os, statistics, sys, time
from app.rag import answer
from score import is_correct
import os
if os.getenv("SYSTEM") == "cached":
    from app.pipeline import answer

SRC = "eval.csv"
OUT = sys.argv[1] if len(sys.argv) > 1 else "results/baseline.csv"
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else None
FIELDS = ["question", "category", "correct", "latency_ms", "tokens_in", "tokens_out",
          "cost", "model", "route", "answer"]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
if LIMIT:
    rows = rows[:LIMIT]

done = set()
if os.path.exists(OUT):
    done = {r["question"] for r in csv.DictReader(open(OUT, encoding="utf-8"))}
new_file = not os.path.exists(OUT)

with open(OUT, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    if new_file:
        w.writeheader()
    for i, r in enumerate(rows, 1):
        if r["question"] in done:
            continue
        t = time.perf_counter()
        for attempt in range(3):
            try:
                res = answer(r["question"])
                break
            except Exception as e:
                print(f"  attempt {attempt + 1} failed: {type(e).__name__}: {e}")
                if attempt == 2:
                    raise
                time.sleep(30)
        ok = is_correct(res["answer"], r["keywords"])
        w.writerow({"question": r["question"], "category": r["category"], "correct": int(ok),
                    "latency_ms": res["latency_ms"], "tokens_in": res["tokens_in"],
                    "tokens_out": res["tokens_out"], "cost": res["cost"],
                    "model": res["model"], "route": res.get("route", ""), "answer": res["answer"].replace("\n", " ")})
        f.flush()
        print(f"{i}/{len(rows)} correct={int(ok)} {time.perf_counter() - t:.0f}s  {r['question'][:55]}")

data = list(csv.DictReader(open(OUT, encoding="utf-8")))
lat = sorted(int(d["latency_ms"]) for d in data)
print("\n=== summary:", OUT, "===")
print("questions:", len(data))
print("accuracy: ", f"{sum(int(d['correct']) for d in data) / len(data):.1%}")
print("total simulated cost: $", f"{sum(float(d['cost']) for d in data):.4f}")
print("cost per request:     $", f"{statistics.mean(float(d['cost']) for d in data):.6f}")
print("latency p50 / p95 (ms):", lat[len(lat) // 2], "/", lat[int(len(lat) * 0.95)])
