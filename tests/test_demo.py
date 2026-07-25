"""Tests that freeze the trap as a contract.

The demo's value is that the vector-miss and the graph-win are reproducible, not
a lucky seed — so these assert both outcomes, plus determinism and complete
provenance.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import corpus
from src.embed import cosine, embed
from src.graph import answer_graph, traverse, link_entity
from src.vector import extract_answer, retrieve


class TestVectorPredictablyWrong(unittest.TestCase):
    def test_top1_is_the_distractor(self):
        top = retrieve(corpus.QUESTION, corpus.CHUNKS, k=1)[0]
        self.assertEqual(top[0], corpus.DISTRACTOR_ID)  # c4, not the answer chunk

    def test_extracted_answer_is_wrong(self):
        _, text, _ = retrieve(corpus.QUESTION, corpus.CHUNKS, k=1)[0]
        self.assertNotEqual(extract_answer(text), corpus.GOLD)
        self.assertEqual(extract_answer(text), "Paris")

    def test_answer_chunk_is_not_top1(self):
        ranked = [c for c, _, _ in retrieve(corpus.QUESTION, corpus.CHUNKS, k=5)]
        self.assertNotEqual(ranked[0], corpus.ANSWER_CHUNK_ID)


class TestEmbedding(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(embed(corpus.QUESTION), embed(corpus.QUESTION))

    def test_distractor_outscores_answer_chunk(self):
        qv = embed(corpus.QUESTION)
        d = cosine(qv, embed(corpus.CHUNKS[corpus.DISTRACTOR_ID]))
        a = cosine(qv, embed(corpus.CHUNKS[corpus.ANSWER_CHUNK_ID]))
        self.assertGreater(d, a)  # this is *why* the vector side loses

    def test_empty_is_zero(self):
        self.assertEqual(cosine({}, embed("anything")), 0.0)


class TestGraphWins(unittest.TestCase):
    def test_answers_the_multihop_question(self):
        node, path = answer_graph(corpus.QUESTION, corpus.GRAPH, corpus.TARGET_TYPE)
        self.assertIsNotNone(node)
        self.assertEqual(node.label, corpus.GOLD)

    def test_provenance_is_complete(self):
        _, path = answer_graph(corpus.QUESTION, corpus.GRAPH, corpus.TARGET_TYPE)
        rendered = path.render(corpus.GRAPH)
        for rel in ("founded_by", "born_in", "capital_of"):
            self.assertIn(rel, rendered)
        self.assertEqual(len(path.edges), 3)  # shortest 3-hop walk

    def test_shortest_path(self):
        seed = link_entity(corpus.QUESTION, corpus.GRAPH)
        self.assertEqual(seed.id, "acme")
        path = traverse(corpus.GRAPH, seed, corpus.TARGET_TYPE)
        self.assertEqual([e.rel for e in path.edges], ["founded_by", "born_in", "capital_of"])

    def test_generalizes_to_2hop(self):
        node, path = answer_graph(corpus.QUESTION_2HOP, corpus.GRAPH, corpus.TARGET_TYPE_2HOP)
        self.assertEqual(node.label, corpus.GOLD_2HOP)
        self.assertEqual(len(path.edges), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
