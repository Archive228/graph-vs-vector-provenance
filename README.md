<div align="center">

<img src="assets/logo.svg" width="104" alt="graph-vs-vector-provenance logo">

# graph-vs-vector-provenance

**On a multi-hop question, vector search returns a similar-but-wrong chunk. A graph walks the answer — and prints the path.**

[Lecture → code](LECTURE.md) · [Run it](#run-it) · [Why vector loses](#why-vector-loses-here)

![license MIT](https://img.shields.io/badge/license-MIT-3fb950) &nbsp;![python 3.9+](https://img.shields.io/badge/python-3.9+-79c0ff) &nbsp;![zero dependencies](https://img.shields.io/badge/dependencies-none-3fb950) &nbsp;![tests 10 passing](https://img.shields.io/badge/tests-10%20passing-3fb950)

![one command](https://img.shields.io/badge/run-one%20command-e3b341) &nbsp;![no keys · no Neo4j](https://img.shields.io/badge/setup-none%20·%20offline-e3b341) &nbsp;![built from a lecture](https://img.shields.io/badge/built%20from-a%20lecture-8957e5)

<br>

<img src="assets/demo.svg" width="800" alt="./run.sh — vector returns Paris, the graph walks to London and prints the path">

</div>

---

Ask *"what is the capital of the country where the founder of ACME was born?"*
The answer, **London**, is not in any single chunk — it's spread across three
facts. A vector retriever ranks chunks by surface similarity, so it returns the
one chunk that shares the query's heaviest words (`ACME`, `capital`) — a
distractor that says **Paris**. A knowledge graph doesn't search, it *navigates*:
it walks typed edges from `ACME` to the answer and prints the exact path it took.

No OpenAI key. No Neo4j. No network. No `pip install`. Pure Python stdlib.

Built to distill one workshop:

> Zach Blumenfeld (Neo4j) — **["Intro to GraphRAG"](https://www.youtube.com/watch?v=J-9EbJBxcbg)**, AI Engineer

Full timestamped map of lecture → code, and every borrowed idea, in [LECTURE.md](LECTURE.md).

## Run it

```bash
git clone https://github.com/Archive228/graph-vs-vector-provenance
cd graph-vs-vector-provenance
./run.sh            # the demo
./run.sh --test     # 10 tests
```

## Why vector loses here

The trap is a *contract*, not a lucky seed. `src/embed.py` builds a bag-of-words
cosine over content words. The distractor chunk `c4` contains **both** of the
query's rarest tokens (`ACME`, `capital`), so it out-scores every chunk in the
actual answer chain — each of which shares only one weak token with the query.
The chunk that names London ranks 2nd and is never retrieved at `k=1`. You can
read the math in `src/embed.py` and the frozen outcome in `tests/test_demo.py`.

The graph wins for a structural reason vector search can't fix: **the answer
isn't in any chunk**. Only walking the relationships assembles it — and the walk
is the provenance:

```
ACME —founded_by→ Ada Lovelace —born_in→ England —capital_of→ London
```

Every hop names its source, relation, and destination. That's an audit trail,
versus the opaque single cosine score the vector side offers.

## The shape

```
question ──┬──► vector.retrieve() ──► top-1 chunk (surface similarity) ──► wrong answer
           └──► graph.answer()    ──► link entity → walk typed edges → answer + path
```

| file | what it is |
|---|---|
| `src/corpus.py` | the one fixture: question, 5 chunks (one fact each + a distractor), the typed graph |
| `src/embed.py` | local stdlib bag-of-words embedding + cosine — deterministic, no keys |
| `src/vector.py` | the baseline: retrieve top-1, extract an answer — sees only surface tokens |
| `src/graph.py` | typed graph, `link_entity` → BFS `traverse` → `Path.render()` provenance |
| `src/demo.py` | prints the side-by-side contrast |

## Honest limits

- **The graph is more setup, not a free lunch.** A real GraphRAG pipeline costs
  more to build and can burn ~10× the tokens of a tuned vector RAG — it wins on
  *faithfulness and auditability*, not always on cost (see
  [francescobrigante/VectorRAG-vs-GraphRAG](https://github.com/francescobrigante/VectorRAG-vs-GraphRAG)).
- **The embedding is a bag-of-words, not a trained model.** A real embedding is
  better on paraphrase — but the failure shown here is *structural*: no single
  chunk contains the answer, so no top-k retriever can assemble it, however good
  the embedding.
- **The graph is hand-authored.** Building the graph from raw text (entity
  extraction, schema) is the hard part in production; this repo isolates the
  *retrieval* difference, which is where the contrast is clearest.

## Attribution

Own code throughout; **ideas** borrowed and credited:

- **Video:** Zach Blumenfeld (Neo4j), *Intro to GraphRAG* — symbolic vs semantic
  similarity, typed natural-language edges, uniqueness keys, provenance-as-path.
- **The multi-hop trap** (facts split across chunks + one similar-but-wrong
  distractor): idea from [freeCodeCamp, *5 Common RAG Failures with Knowledge Graphs*](https://www.freecodecamp.org/news/how-to-solve-5-common-rag-failures-with-knowledge-graphs/) — text rewritten.
- **Provenance as an explicit query/entity trail:** [vitali87/code-graph-rag](https://github.com/vitali87/code-graph-rag) (MIT), reimplemented as an edge-path render.
- **"Costlier but more faithful" honest stance:** [francescobrigante/VectorRAG-vs-GraphRAG](https://github.com/francescobrigante/VectorRAG-vs-GraphRAG) (MIT).
- **Multi-hop lineage:** [HippoRAG](https://github.com/OSU-NLP-Group/HippoRAG) (MIT) & [HotpotQA](https://hotpotqa.github.io/).
- **Zero-dep offline contract:** sibling repos [verifier-gate](https://github.com/Archive228/verifier-gate) / [adversarial-contract-gate](https://github.com/Archive228/adversarial-contract-gate) (MIT).

## License

MIT — see [LICENSE](LICENSE). All code here is original; nothing is vendored.

---

<div align="center">

Built from a real lecture, mapped to it in [LECTURE.md](LECTURE.md) — not a rehash of a rehash.<br>If it made the idea click, ⭐ it.

</div>
