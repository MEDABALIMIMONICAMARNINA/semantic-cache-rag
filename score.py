import re


def is_correct(answer: str, keywords: str) -> bool:
    """';' = all of these must match; '|' = any of these alternatives."""
    return all(
        any(re.search(r"\b" + re.escape(a.strip()), answer, re.I) for a in group.split("|"))
        for group in keywords.split(";")
    )
