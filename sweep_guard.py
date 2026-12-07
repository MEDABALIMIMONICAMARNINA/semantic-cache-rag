import csv
import numpy as np
from app.cache import normalize, signature
from app.rag import embed


def unit(t):
    v = np.array(embed(normalize(t))); return v / np.linalg.norm(v)


rows = list(csv.DictReader(open("pairs.csv", encoding="utf-8")))
sims = np.array([float(unit(r["a"]) @ unit(r["b"])) for r in rows])
labels = np.array([int(r["label"]) for r in rows])
same = np.array([signature(r["a"]) == signature(r["b"]) for r in rows])
P, N = labels == 1, labels == 0

print("threshold | plain: hits / false | guarded: hits / false")
best = None
for t in np.round(np.arange(0.70, 0.951, 0.01), 2):
    ph, pf = int((sims[P] >= t).sum()), int((sims[N] >= t).sum())
    gh, gf = int(((sims >= t) & same)[P].sum()), int(((sims >= t) & same)[N].sum())
    print(f"  {t:.2f}    |  {ph:2d}/{P.sum()}  {pf:2d}/{N.sum()}    |  {gh:2d}/{P.sum()}  {gf:2d}/{N.sum()}")
    if gf == 0 and best is None:
        best = (t, gh)
print(f"\nguard keeps {int(same[P].sum())}/{P.sum()} paraphrases and blocks "
      f"{int((~same[N]).sum())}/{N.sum()} near-misses before any threshold")
if best:
    print(f"guarded: lowest zero-false-hit threshold {best[0]:.2f} -> {best[1]}/{P.sum()} paraphrase hits")
