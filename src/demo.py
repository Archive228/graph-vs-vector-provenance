"""Runnable demo. `./run.sh` lands here."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import corpus                       # noqa: E402
from src.graph import answer_graph           # noqa: E402
from src.vector import extract_answer, retrieve  # noqa: E402

BAR = "─" * 60


def main() -> int:
    print(BAR)
    print("graph-vs-vector-provenance")
    print(f"question   {corpus.QUESTION}")
    print(f"gold       {corpus.GOLD}")
    print("retriever  local bag-of-words cosine (offline, deterministic)")
    print(BAR)

    # VECTOR side
    top = retrieve(corpus.QUESTION, corpus.CHUNKS, k=1)[0]
    cid, text, score = top
    v_answer = extract_answer(text)
    ranked = [c for c, _, _ in _rank(corpus.QUESTION, corpus.CHUNKS)]
    ans_rank = ranked.index(corpus.ANSWER_CHUNK_ID) + 1
    print(f"VECTOR   top-1 chunk {cid}  (cos={score:.2f})")
    print(f'         "{text}"')
    print(f"         extracted answer: {v_answer}   {'✓' if v_answer == corpus.GOLD else '✗'}")
    print(f"         (the chunk that names {corpus.GOLD}, {corpus.ANSWER_CHUNK_ID}, ranked {ans_rank} — never retrieved)")
    print()

    # GRAPH side
    node, path = answer_graph(corpus.QUESTION, corpus.GRAPH, corpus.TARGET_TYPE)
    g_answer = node.label if node else "(no answer)"
    print(f"GRAPH    answer: {g_answer}   {'✓' if g_answer == corpus.GOLD else '✗'}")
    print(f"         path: {path.render(corpus.GRAPH) if path else '(none)'}")
    if path:
        print(f"         provenance: {len(path.edges)} edges, {len(path.nodes(corpus.GRAPH))} nodes, shortest walk")
    print(BAR)

    ok = v_answer != corpus.GOLD and g_answer == corpus.GOLD
    print("result   vector similar-but-wrong · graph correct + provenance" if ok
          else "SELF-CHECK FAILED")
    print(BAR)
    return 0 if ok else 1


def _rank(query, chunks):
    from src.embed import cosine, embed
    qv = embed(query)
    s = [(cid, text, cosine(qv, embed(text))) for cid, text in chunks.items()]
    s.sort(key=lambda t: (-t[2], t[0]))
    return s


if __name__ == "__main__":
    if "--test" in sys.argv:
        import unittest
        sys.argv = [sys.argv[0]]
        unittest.main(module=None, defaultTest="tests.test_demo", exit=True)
    raise SystemExit(main())
