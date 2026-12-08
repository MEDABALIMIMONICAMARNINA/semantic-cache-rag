# Semantic caching and cost-aware routing for RAG

![tests](https://github.com/MEDABALIMIMONICAMARNINA/semantic-cache-rag/actions/workflows/ci.yml/badge.svg)

A RAG service over 68 Wikipedia space-exploration articles that cuts LLM cost with a
semantic cache and a cost-aware router. Every number below comes from a repeatable
eval run against a plain "always use the large model" baseline on a 44-question set.

## Architecture

```mermaid
flowchart LR
    Q[Query] --> N[Normalize and embed]
    N --> C{Cache hit}
    C -->|yes| A[Return stored answer]
    C -->|no| R[Retrieve top 3 chunks]
    R --> RT{Router}
    RT -->|simple| S[llama3.2 1b]
    RT -->|complex| L[llama3.2 3b]
    S -->|weak answer| L
    S --> W[Cache write and log]
    L --> W
```

Cache rules: cosine similarity at least 0.90, an entity guard (numbers and names must match),
a corpus-version tag, a 24 h TTL, and no caching of errors or "I don't know" answers.

## Results

Cost is simulated from a price table ($0.10 / $1.00 per 1M tokens for the 1B / 3B model),
because the models run locally for free.

| System | Accuracy | Cost per request | vs baseline |
|---|---|---|---|
| Baseline: always the 3B model | 95.5% (42/44) | $0.000964 | n/a |
| Router v1 + cache, unique questions | 86.4% (38/44) | $0.000643 | -33% |
| Router v2 + cache, unique questions | 93.2% (41/44) | $0.000768 | -20% |
| Exact repeats (cache replay) | 93.2% | $0.000047 | -95% |
| Blended, 50% repeats (an assumption) | 93.2% | $0.000407 | -58% |

- Cache-hit latency: median about 50 ms (no model call).
- v1 escalated 16 of 44 questions to the large model; v2 escalated 9.
- Router accuracy against hand labels: 42/44 (in-sample).

### Cache threshold

80 labelled pairs (40 paraphrases that should hit, 40 near-misses that must not, such as
"Apollo 11" vs "Apollo 13"). The lowest threshold with zero false hits was 0.88, which
catches 7 of 40 paraphrases (18%). I deployed 0.90 for margin (5 of 40). An entity guard
blocks 37 of 40 near-misses before the threshold applies but does not raise the hit rate.
Exact repeats hit at about 1.0.

## Dashboard

![Dashboard page 1](docs/dashboard-page1.png)

![Dashboard page 2](docs/dashboard-page2.png)

Dashboard over all logged requests (eval runs, replay and tests), so these totals are not the headline results. Model-route latency is indicative only; cache-hit latency is reliable. [Full PDF](docs/dashboard.pdf)

## Quick start

```bash
docker compose up -d                 # Qdrant
ollama pull llama3.2:1b && ollama pull llama3.2:3b
pip install -r requirements.txt
python fetch_corpus.py               # downloads the corpus
python ingest.py                     # chunk, embed, index
python eval.py                       # baseline (always the 3B model)
SYSTEM=cached python eval.py results/full_v2.csv
python compare.py results/baseline_final.csv results/full_v2_final.csv
streamlit run dashboard.py
pytest tests -q
```

## Limitations

- Cost is simulated from a price table, not billed.
- The eval set is small (44 questions). One question is worth 2.3 points, so accuracy
  differences here are within noise.
- The router rules and the v2 changes were written while looking at this same eval set, so
  the v2 numbers are in-sample and probably optimistic.
- Keywords for three questions were loosened after reading the answers; all systems are scored
  with the same final keywords.
- The 50% repeat share is an assumption, not measured traffic. At a safe threshold most
  paraphrases still miss the cache, so real savings depend on how repetitive traffic is.
- The 1B model sometimes gives confident wrong answers that escalation does not catch.
- A cache keeps serving a wrong answer until the TTL expires or the corpus version changes.
- Latency of the model routes is not reported: it was measured on a CPU-only laptop under
  resource contention. Cache-hit latency is reliable.
- One eval run was resumed after Ollama timeouts.
