import os, re

VERSION = os.getenv("ROUTER_VERSION", "v2")   # v1 = original rules, v2 = + superlative rule, looser escalation
ANY_COMPLEX = r"\b(compare|difference|versus|vs|caused|cause|reason|both|which two)\b"
QUESTION_WORDS = r"\b(what|which|who|when|where|why|how)\b"
SUPERLATIVE = r"\b(first|last|earliest|oldest|largest|farthest|longest|only)\b"


def classify(query: str, scores=None) -> str:
    """Rule-based: returns 'simple' or 'complex'."""
    q = query.lower()
    s = 0
    if re.match(r"\s*(why|explain|compare)\b", q) or re.match(r"\s*how (did|does|do|can|would)\b", q) \
            or re.search(ANY_COMPLEX, q):
        s += 2
    if len(re.findall(QUESTION_WORDS, q)) >= 2:   # multi-part question
        s += 2
    if " and " in q:
        s += 1
    if len(q.split()) >= 16:
        s += 1
    if scores and scores[0] < 0.30:               # weak retrieval: hand it to the stronger model
        s += 2
    if VERSION == "v2" and re.search(SUPERLATIVE, q):   # small model mixes up "first X" facts
        s += 2
    return "complex" if s >= 2 else "simple"


def needs_escalation(answer: str) -> bool:
    a = answer.strip().lower()
    if len(a) < 15 or "i don't know" in a:
        return True
    return VERSION == "v1" and "[" not in a
