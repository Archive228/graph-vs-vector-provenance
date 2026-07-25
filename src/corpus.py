"""The single hand-authored fixture: the question, the chunks, and the graph.

Everything the demo shows is a property of this fixture, so the vector-miss and
the graph-win are a *contract*, not an accident. Each chunk carries exactly one
fact, so no single chunk can answer the multi-hop question — that is the whole
point. One chunk (c4) is an engineered distractor: it shares the two heaviest
query tokens ("ACME", "capital") while carrying zero relational value.

Trap shape adapted (idea only, text rewritten) from freeCodeCamp's "How to Solve
5 Common RAG Failures with Knowledge Graphs" — see LECTURE.md for full credit.
"""
from __future__ import annotations

from src.graph import Edge, Graph, Node

# --- the multi-hop question ------------------------------------------------
QUESTION = "What is the capital of the country where the founder of ACME was born?"
GOLD = "London"          # ACME -> Ada Lovelace -> England -> London
TARGET_TYPE = "City"

# --- the corpus: one fact per chunk ----------------------------------------
CHUNKS = {
    "c1": "ACME Corporation was founded by Ada Lovelace in the early days of the company.",
    "c2": "Ada Lovelace was born in England, where she spent her early life.",
    "c3": "The capital of England is London, a major financial center.",
    # c4 is the trap: 'ACME' + 'capital' are the query's rarest tokens, so a
    # surface-similarity retriever ranks this chunk first — and it says Paris.
    "c4": "ACME Corporation raised its startup capital from investors based in Paris.",
    "c5": "London is known for its museums and historic landmarks.",
}
DISTRACTOR_ID = "c4"     # the chunk a vector baseline predictably returns
ANSWER_CHUNK_ID = "c3"   # the chunk that actually names the answer — never top-1

# --- the knowledge graph: the same facts, but typed and connected ----------
GRAPH = Graph(
    nodes={
        "acme": Node("acme", "Company", "ACME"),
        "ada": Node("ada", "Person", "Ada Lovelace"),
        "england": Node("england", "Country", "England"),
        "london": Node("london", "City", "London"),
    },
    edges=[
        Edge("acme", "founded_by", "ada"),
        Edge("ada", "born_in", "england"),
        Edge("england", "capital_of", "london"),
    ],
)

# a second, shorter question so the mechanism is shown to generalize (tests)
QUESTION_2HOP = "Which country is the founder of ACME from?"
GOLD_2HOP = "England"
TARGET_TYPE_2HOP = "Country"
