import csv, statistics, sys
from score import is_correct

kw = {r["question"]: r["keywords"] for r in csv.DictReader(open("eval.csv", encoding="utf-8"))}


def load(path):
    seen, rows = set(), []
    for d in csv.DictReader(open(path, encoding="utf-8")):
        if d["question"] in seen:
            continue
        seen.add(d["question"])
        d["ok"] = int(is_correct(d["answer"], kw[d["question"]]))
        rows.append(d)
    return rows


def stats(rows):
    lat = sorted(int(d["latency_ms"]) for d in rows)
    return {
        "n": len(rows),
        "acc": sum(d["ok"] for d in rows) / len(rows),
        "cost": statistics.mean(float(d["cost"]) for d in rows),
        "p50": lat[len(lat) // 2],
        "p95": lat[int(len(lat) * 0.95)],
        "routes": {r: sum(1 for d in rows if d.get("route") == r)
                   for r in ("simple", "complex", "escalated", "cache")},
    }


base = stats(load("results/baseline_final.csv"))
print(f"{'system':14}{'n':>4}{'accuracy':>10}{'$/request':>12}{'p50 ms':>9}{'p95 ms':>9}  routes")
print(f"{'baseline':14}{base['n']:4d}{base['acc']:10.1%}{base['cost']:12.6f}{base['p50']:9d}{base['p95']:9d}")
for path in sys.argv[1:]:
    s = stats(load(path))
    name = path.split("/")[-1].replace(".csv", "")
    print(f"{name:14}{s['n']:4d}{s['acc']:10.1%}{s['cost']:12.6f}{s['p50']:9d}{s['p95']:9d}  {s['routes']}")
    print(f"   cost change: {(s['cost'] - base['cost']) / base['cost']:+.0%}   "
          f"p95 change: {(s['p95'] - base['p95']) / base['p95']:+.0%}   "
          f"accuracy change: {(s['acc'] - base['acc']) * 100:+.1f} pts")
