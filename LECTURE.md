# The lecture this repo distills

**Zach Blumenfeld (Neo4j) — "Intro to GraphRAG"**
https://www.youtube.com/watch?v=J-9EbJBxcbg · AI Engineer · ~78 min, hands-on workshop.

This repo is a faithful *distillation* of the workshop's core idea into the
smallest runnable artifact: it re-implements the mechanisms in plain-stdlib
Python (no Neo4j, no keys) so the graph-vs-vector difference runs in one command.
Nothing is copied — the ideas below are credited to the talk; the code is original.

---

## The one idea

The workshop's thesis is that a knowledge graph gives an agent **control over
how data is retrieved, and the ability to explain that retrieval** — instead of
an opaque similarity score. This repo is that sentence made runnable: the graph
answers a multi-hop question *and prints the path it walked*.

Paraphrased from the talk (lightly cleaned of auto-caption stutters):

> "why the heck do we need this knowledge graph thing in the middle?" — 09:54
> "by making that schema available to the agent … you're going to be able to have
> a lot more control over how data is retrieved more accurately, explain the
> retrieval logic better." — 10:33
> "another way to measure similarity beyond just semantic similarity — measuring
> … exact shared skills." — 33:45
> "nodes being nouns, relationships being verbs, and how to connect those
> together." — 41:58

---

## Map: workshop → code

| workshop moment | in this repo |
|---|---|
| **09:54** why a knowledge graph "in the middle" at all | the whole demo: the answer isn't in any chunk, only the graph assembles it |
| **10:33** more control + *explain the retrieval* | `src/graph.py::Path.render()` prints the exact edge chain beside the answer — the explanation |
| **33:45** similarity **beyond semantic** — structural / shared facts | `src/graph.py` walks typed edges (symbolic) vs `src/vector.py` cosine (sub-symbolic) |
| **41:58** nodes = nouns, relationships = verbs | `Node(type,label)` + `Edge(rel)` with natural-language relation names (`founded_by`, `born_in`, `capital_of`) |
| Module 1: `Person.email` uniqueness key before load | graph nodes keyed by a unique id in a dict — O(1) lookup, the stdlib analogue of a node-key constraint |
| Module 1: retrieval as **navigating a map**, not searching | `traverse()` is BFS over an adjacency map — it navigates edges, it doesn't rank by similarity |
| Module 3: narrow **expert tools** over raw text-to-cypher | `link_entity` / `traverse` / `answer_graph` are small, verified graph operations, not a free-form query |

---

## What you see when you run it

```
VECTOR   top-1 chunk c4  (cos=0.32)  → "Paris"   ✗
GRAPH    answer: London   ✓
         path: ACME —founded_by→ Ada Lovelace —born_in→ England —capital_of→ London
```

The vector side loses because the distractor chunk shares the query's two heaviest
tokens; the graph side wins because the answer literally isn't in any single chunk.
Both are frozen as a contract in `tests/test_demo.py`.

---

## Honest note (not in the hype)

Graphs are not a free win. Building the graph from raw text is the hard part, and
a full GraphRAG pipeline can cost ~10× the tokens of a tuned vector RAG — it wins
on **faithfulness and auditability**, not always on cost or latency
([francescobrigante/VectorRAG-vs-GraphRAG](https://github.com/francescobrigante/VectorRAG-vs-GraphRAG)).
This repo isolates the one place the graph is unambiguously better: a question
whose answer is spread across chunks, where the walk itself is the proof.
