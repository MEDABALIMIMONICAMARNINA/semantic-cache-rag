import csv
from app.router import classify

rows = list(csv.DictReader(open("eval.csv", encoding="utf-8")))
wrong = []
for r in rows:
    truth = "complex" if r["category"] == "complex" else "simple"
    if classify(r["question"]) != truth:
        wrong.append((truth, r["question"]))
print(f"router accuracy: {len(rows) - len(wrong)}/{len(rows)} = {1 - len(wrong) / len(rows):.0%}")
for t, q in wrong:
    print(f"  should be {t}: {q}")
