def hit_rate(results: list[list[str]], expected: list[str]) -> float:
    return sum(e in r for r, e in zip(results, expected)) / len(expected)


def mrr(results: list[list[str]], expected: list[str]) -> float:
    total = 0.0
    for r, e in zip(results, expected):
        if e in r:
            total += 1 / (r.index(e) + 1)
    return total / len(expected)


def groundedness(answer: str, contexts: list[str]) -> float:
    """Share of answer tokens that appear in retrieved context (cheap proxy)."""
    toks = [t for t in answer.lower().split() if len(t) > 3]
    if not toks:
        return 0.0
    ctx = " ".join(contexts).lower()
    return sum(t in ctx for t in toks) / len(toks)
