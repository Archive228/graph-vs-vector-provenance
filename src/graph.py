"""A toy typed knowledge graph + traversal + provenance.

The graph holds the same facts as the corpus, but as typed nodes and typed
edges. Answering is *navigation*: seed on the entity named in the question, walk
edges until you reach a node of the target type, and the walk itself is the
provenance — every hop names its source, relation, and destination.

Provenance-as-explicit-path is reimplemented (own code) from the NL→Cypher→source
idea in vitali87/code-graph-rag (MIT). See LECTURE.md.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Node:
    id: str
    type: str
    label: str


@dataclass(frozen=True)
class Edge:
    src: str
    rel: str
    dst: str


@dataclass
class Graph:
    nodes: Dict[str, Node]
    edges: List[Edge]
    _adj: Dict[str, List[Edge]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for e in self.edges:
            self._adj.setdefault(e.src, []).append(e)

    def neighbors(self, node_id: str) -> List[Edge]:
        return self._adj.get(node_id, [])


@dataclass
class Path:
    edges: List[Edge]

    def nodes(self, graph: "Graph") -> List[Node]:
        if not self.edges:
            return []
        ids = [self.edges[0].src] + [e.dst for e in self.edges]
        return [graph.nodes[i] for i in ids]

    def render(self, graph: "Graph") -> str:
        if not self.edges:
            return "(empty)"
        out = graph.nodes[self.edges[0].src].label
        for e in self.edges:
            out += f" —{e.rel}→ {graph.nodes[e.dst].label}"
        return out


def link_entity(question: str, graph: Graph) -> Optional[Node]:
    """Seed on the node whose label token appears in the question (plain match)."""
    q = question.lower()
    # prefer the longest label match, so "Ada Lovelace" beats a bare token
    best = None
    for node in graph.nodes.values():
        if node.label.lower() in q or any(tok in q.split() for tok in node.label.lower().split()):
            if best is None or len(node.label) > len(best.label):
                best = node
    return best


def traverse(graph: Graph, seed: Node, target_type: str, max_hops: int = 4) -> Optional[Path]:
    """BFS from seed to the nearest node of target_type. Returns the shortest path."""
    queue: deque[Tuple[str, List[Edge]]] = deque([(seed.id, [])])
    seen = {seed.id}
    while queue:
        node_id, path = queue.popleft()
        if graph.nodes[node_id].type == target_type and path:
            return Path(path)
        if len(path) >= max_hops:
            continue
        for e in graph.neighbors(node_id):
            if e.dst not in seen:
                seen.add(e.dst)
                queue.append((e.dst, path + [e]))
    return None


def answer_graph(question: str, graph: Graph, target_type: str) -> Tuple[Optional[Node], Optional[Path]]:
    seed = link_entity(question, graph)
    if seed is None:
        return None, None
    path = traverse(graph, seed, target_type)
    if path is None:
        return None, None
    return path.nodes(graph)[-1], path
