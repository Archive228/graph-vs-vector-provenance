"""A local, training-free embedding — pure stdlib, deterministic bit-for-bit.

This is the honest stand-in for an OpenAI embedding. It is a bag-of-words
term-frequency vector over content words (a small fixed stop-list is removed so
that "the/of/is" don't drown out "ACME/capital"). Cosine similarity over this
surface overlap is exactly the kind of similarity a real vector store computes —
and it has the same blind spot: surface tokens don't encode a chain of facts.

No weights on disk, no corpus needed, no randomness: embed(text) is a function
of the string alone. Run `python3 -m src.embed` to see it self-check.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict

# The smallest stop-list that keeps the demo honest: only truly contentless
# function words. Nothing domain-specific, nothing that would rig the result.
STOP = frozenset("""
a an and are as at be by for from has have in into is it its of on or that the
their to was were what when where which who will with you your
""".split())

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in STOP]


def embed(text: str) -> Dict[str, float]:
    """Sparse term-frequency vector with sublinear (1+log) damping."""
    counts = Counter(tokenize(text))
    return {tok: 1.0 + math.log(tf) for tok, tf in counts.items()}


def cosine(a: Dict[str, float], b: Dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(a[k] * b[k] for k in a.keys() & b.keys())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


if __name__ == "__main__":
    q = "What is the capital of the country where the founder of ACME was born?"
    print("query content tokens:", tokenize(q))
    c4 = "ACME Corporation raised its startup capital from investors based in Paris."
    c3 = "The capital of England is London, a major financial center."
    print(f"cos(query, c4 distractor) = {cosine(embed(q), embed(c4)):.3f}")
    print(f"cos(query, c3 answer)     = {cosine(embed(q), embed(c3)):.3f}")
