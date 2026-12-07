#!/bin/bash
cd ~/semantic-cache-rag
source .venv/bin/activate
while pgrep -f "eval.py results/full_v2.csv" > /dev/null; do sleep 30; done
n=$(python3 -c "import csv; print(len(list(csv.DictReader(open('results/full_v2.csv')))))")
if [ "$n" -ge 44 ]; then
  cp results/full_v2.csv results/full_v2_final.csv
  python compare.py results/full_final.csv results/full_v2_final.csv > v2_report.txt
  python3 -c "import csv; [print(r['route'], '|', r['question'], '->', r['answer'][:110]) for r in csv.DictReader(open('results/full_v2_final.csv')) if r['correct']=='0']" >> v2_report.txt
  echo "DONE" >> v2_report.txt
else
  echo "STOPPED EARLY at $n questions, not finished" > v2_report.txt
fi
