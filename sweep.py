import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from app.cache import normalize
from app.rag import embed


def unit(text):
    v = np.array(embed(normalize(text)))
    return v / np.linalg.norm(v)


rows = list(csv.DictReader(open("pairs.csv", encoding="utf-8")))
sims = np.array([float(unit(r["a"]) @ unit(r["b"])) for r in rows])
labels = np.array([int(r["label"]) for r in rows])
pos, neg = sims[labels == 1], sims[labels == 0]

print(f"paraphrase similarity: min {pos.min():.3f}  median {np.median(pos):.3f}  max {pos.max():.3f}")
print(f"near-miss similarity:  min {neg.min():.3f}  median {np.median(neg):.3f}  max {neg.max():.3f}\n")

thresholds = np.round(np.arange(0.70, 0.981, 0.01), 2)
hit_rate, false_hits = [], []
print("threshold  paraphrase hits   false hits")
for t in thresholds:
    h = int((pos >= t).sum())
    f = int((neg >= t).sum())
    hit_rate.append(h / len(pos)); false_hits.append(f)
    print(f"  {t:.2f}      {h:2d}/{len(pos)}            {f:2d}/{len(neg)}")

safe = [t for t, f in zip(thresholds, false_hits) if f == 0]
if safe:
    t = safe[0]
    i = list(thresholds).index(t)
    print(f"\nLowest threshold with zero false hits: {t:.2f} "
          f"(catches {hit_rate[i]:.0%} of paraphrases)")
else:
    print("\nNo threshold up to 0.98 gives zero false hits.")

import os
os.makedirs("results", exist_ok=True)
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(thresholds, hit_rate, label="paraphrase hit rate")
ax.set_xlabel("similarity threshold"); ax.set_ylabel("paraphrase hit rate")
ax2 = ax.twinx()
ax2.plot(thresholds, false_hits, color="red", label="false hits (near-misses)")
ax2.set_ylabel("false hits")
fig.legend(loc="upper right", bbox_to_anchor=(0.88, 0.88))
fig.tight_layout(); fig.savefig("results/threshold_sweep.png", dpi=150)
print("chart saved: results/threshold_sweep.png")
