SMALL_MODEL = "llama3.2:1b"
LARGE_MODEL = "llama3.2:3b"

# Simulated price in USD per 1M tokens (local models are free, so this is a stand-in)
PRICE_PER_1M = {"llama3.2:1b": 0.10, "llama3.2:3b": 1.00}

OLLAMA_URL = "http://localhost:11434/api/chat"
QDRANT_HOST, QDRANT_PORT = "localhost", 6333
DOCS_COLLECTION = "docs"
CACHE_COLLECTION = "cache"
TOP_K = 3


def cost(model: str, tokens_in: int, tokens_out: int) -> float:
    return (tokens_in + tokens_out) * PRICE_PER_1M[model] / 1_000_000

CACHE_THRESHOLD = 0.90   # chosen by sweep.py, margin above worst near-miss
CACHE_TTL_S = 86400      # second safety net: entries expire after 24 h
CORPUS_VERSION = 1       # bump whenever documents are re-ingested
ENTITY_GUARD = True
