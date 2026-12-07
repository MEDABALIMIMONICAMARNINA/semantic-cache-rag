import csv
from score import is_correct

kw = {r["question"]: r["keywords"] for r in csv.DictReader(open("eval.csv", encoding="utf-8"))}


def load(path):
    seen, rows = set(), []
    for d in csv.DictReader(open(path, encoding="utf-8")):
        if d["question"] not in seen:
            seen.add(d["question"])
            d["ok"] = int(is_correct(d["answer"], kw[d["question"]]))
            rows.append(d)
    return rows


base = load("results/baseline_final.csv")
uniq = load("results/full_v2_final.csv")
rep = load("results/replay_final.csv")

base_cost = 2 * sum(float(d["cost"]) for d in base)          # baseline has no cache: repeats cost again
new_cost = sum(float(d["cost"]) for d in uniq + rep)
hits = sum(1 for d in rep if d.get("route") == "cache")
n_new = len(uniq) + len(rep)
print(f"workload: {len(uniq)} unique + {len(rep)} repeat requests (50% repeats, an assumption)")
print(f"cache hits on repeats: {hits}/{len(rep)}")
print(f"cost per request: baseline ${base_cost / (2 * len(base)):.6f}  new ${new_cost / n_new:.6f}"
      f"  -> {(new_cost - base_cost) / base_cost:+.0%}")
print(f"accuracy: baseline {sum(d['ok'] for d in base) / len(base):.1%}  "
      f"new {sum(d['ok'] for d in uniq + rep) / n_new:.1%}")
