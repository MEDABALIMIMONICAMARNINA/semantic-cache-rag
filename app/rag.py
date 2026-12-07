import time
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from app.config import DOCS_COLLECTION, LARGE_MODEL, QDRANT_HOST, QDRANT_PORT, TOP_K
from app.llm import generate

client = QdrantClient(QDRANT_HOST, port=QDRANT_PORT)
model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(text: str) -> list[float]:
    return model.encode(text).tolist()


def retrieve(vec, k: int = TOP_K):
    res = client.query_points(DOCS_COLLECTION, query=vec, limit=k)
    chunks = [{"doc": p.payload["doc"], "text": p.payload["text"]} for p in res.points]
    return chunks, [p.score for p in res.points]


def answer(query: str, model_name: str = LARGE_MODEL) -> dict:
    """Plain RAG: always uses one model. This is the baseline."""
    t0 = time.perf_counter()
    chunks, scores = retrieve(embed(query))
    out = generate(query, chunks, model_name)
    out["sources"] = sorted({c["doc"] for c in chunks})
    out["scores"] = scores
    out["latency_ms"] = round((time.perf_counter() - t0) * 1000)
    return out
