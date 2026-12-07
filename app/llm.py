import httpx
from app.config import OLLAMA_URL, cost

SYSTEM = (
    "Answer the question using ONLY the numbered context passages. "
    "Reply with one short sentence that states the answer in words, then add the passage "
    "number in brackets, for example: Neil Armstrong was first [2]. "
    "Never reply with only a citation. If the context does not contain the answer, say "
    "\"I don't know based on the provided documents.\""
)


def generate(question: str, chunks: list[dict], model: str) -> dict:
    context = "\n".join(f"[{i + 1}] ({c['doc']}) {c['text']}" for i, c in enumerate(chunks))
    r = httpx.post(
        OLLAMA_URL,
        json={
            "model": model,
            "stream": False,
            "options": {"temperature": 0, "num_predict": 150},
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
        },
        timeout=300,
    )
    r.raise_for_status()
    d = r.json()
    tin, tout = d.get("prompt_eval_count", 0), d.get("eval_count", 0)
    return {
        "answer": d["message"]["content"],
        "model": model,
        "tokens_in": tin,
        "tokens_out": tout,
        "cost": cost(model, tin, tout),
    }
