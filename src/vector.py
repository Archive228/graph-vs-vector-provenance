"""The vector baseline: retrieve the single most similar chunk, extract an answer.

It sees only surface tokens, so on a multi-hop question it returns the chunk that
shares the most (and heaviest) words with the query — which here is the trap
chunk c4 — and a naive extractor pulls the wrong place name out of it.

A real system would use a trained embedding, but the failure mode is identical:
top-k similarity does not assemble a fact that lives across several chunks.
"""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

from src.embed import cosine, embed


def retrieve(query: str, chunks: Dict[str, str], k: int = 1) -> List[Tuple[str, str, float]]:
    """Rank chunks by cosine to the query; return the top-k (id, text, score)."""
    qv = embed(query)
    scored = [(cid, text, cosine(qv, embed(text))) for cid, text in chunks.items()]
    scored.sort(key=lambda t: (-t[2], t[0]))  # stable: score desc, then id
    return scored[:k]


_CAP = re.compile(r"\b([A-Z][a-z]+)\b")
_NOT_PLACES = {"ACME", "Corporation", "Ada", "Lovelace", "The"}


def extract_answer(chunk: str) -> str:
    """Naive answer span: the last capitalized token that isn't the subject.

    On the trap chunk this returns 'Paris' — a concrete, confidently wrong answer,
    which is exactly what makes single-chunk retrieval dangerous rather than merely
    unhelpful.
    """
    caps = [w for w in _CAP.findall(chunk) if w not in _NOT_PLACES]
    return caps[-1] if caps else "(no answer)"
