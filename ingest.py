import pathlib
from qdrant_client import models as qm
from app.config import DOCS_COLLECTION
from app.rag import client, model

CHUNK_WORDS, OVERLAP = 200, 30


def chunk(text: str):
    words = text.split()
    step = CHUNK_WORDS - OVERLAP
    for start in range(0, max(len(words), 1), step):
        piece = " ".join(words[start:start + CHUNK_WORDS])
        if len(piece.split()) >= 40:
            yield piece


if client.collection_exists(DOCS_COLLECTION):
    client.delete_collection(DOCS_COLLECTION)
client.create_collection(DOCS_COLLECTION,
                         vectors_config=qm.VectorParams(size=384, distance=qm.Distance.COSINE))

rows = []
for f in sorted(pathlib.Path("data/docs").glob("*.txt")):
    for piece in chunk(f.read_text(encoding="utf-8")):
        rows.append((f.stem, piece))
print(f"{len(rows)} chunks from documents, embedding...")

BATCH = 128
for i in range(0, len(rows), BATCH):
    batch = rows[i:i + BATCH]
    vecs = model.encode([t for _, t in batch]).tolist()
    client.upsert(DOCS_COLLECTION, points=[
        qm.PointStruct(id=i + j, vector=v, payload={"doc": d, "text": t})
        for j, ((d, t), v) in enumerate(zip(batch, vecs))
    ])
    print(f"{min(i + BATCH, len(rows))}/{len(rows)}")
print("total points:", client.count(DOCS_COLLECTION).count)
