"""Edge list graph representation.

The edge list is the simplest graph representation: a collection of
(vertex, vertex) pairs (optionally weighted).  It is space-efficient for
sparse graphs and a natural fit for algorithms that iterate over edges
(Kruskal, Bellman-Ford, etc.).  Adjacency queries are O(E).

Vertices must be hashable (they are stored in a set).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable, Iterator, List, Set


@dataclass(frozen=True)
class Edge:
    u: Hashable
    v: Hashable
    weight: float = 1.0

    def __iter__(self) -> Iterator[Hashable]:
        yield self.u
        yield self.v


class EdgeListGraph:
    """Simple (no multi-edges) graph stored as a list of `Edge` objects."""

    def __init__(self, directed: bool = False) -> None:
        self._directed = directed
        self._vertices: Set[Hashable] = set()
        self._edges: List[Edge] = []

    # ------------------------------------------------------------------ info
    @property
    def directed(self) -> bool:
        return self._directed

    @property
    def vertices(self) -> Set[Hashable]:
        return set(self._vertices)

    @property
    def edges(self) -> List[Edge]:
        return list(self._edges)

    # --------------------------------------------------------------- mutate
    def add_vertex(self, v: Hashable) -> None:
        self._vertices.add(v)

    def add_edge(self, u: Hashable, v: Hashable, weight: float = 1.0) -> None:
        if self.has_edge(u, v):
            raise ValueError(f"edge ({u!r}, {v!r}) already exists")
        self._vertices.add(u)
        self._vertices.add(v)
        self._edges.append(Edge(u, v, weight))

    def remove_edge(self, u: Hashable, v: Hashable) -> bool:
        for i, e in enumerate(self._edges):
            if self._matches(e, u, v):
                del self._edges[i]
                return True
        return False

    def remove_vertex(self, v: Hashable) -> bool:
        if v not in self._vertices:
            return False
        self._vertices.discard(v)
        self._edges = [e for e in self._edges if e.u != v and e.v != v]
        return True

    # -------------------------------------------------------------- queries
    def _matches(self, e: Edge, u: Hashable, v: Hashable) -> bool:
        if e.u == u and e.v == v:
            return True
        return (not self._directed) and e.u == v and e.v == u

    def has_edge(self, u: Hashable, v: Hashable) -> bool:
        return any(self._matches(e, u, v) for e in self._edges)

    def neighbors(self, v: Hashable) -> List[Hashable]:
        out: List[Hashable] = []
        for e in self._edges:
            if e.u == v:
                out.append(e.v)
            elif not self._directed and e.v == v:
                out.append(e.u)
        return out

    def degree(self, v: Hashable) -> int:
        """Total incident edges.  A self-loop counts as 2."""
        return sum((e.u == v) + (e.v == v) for e in self._edges)

    def in_degree(self, v: Hashable) -> int:
        if not self._directed:
            raise ValueError("in_degree is only defined for directed graphs")
        return sum(1 for e in self._edges if e.v == v)

    def out_degree(self, v: Hashable) -> int:
        if not self._directed:
            raise ValueError("out_degree is only defined for directed graphs")
        return sum(1 for e in self._edges if e.u == v)

    # ------------------------------------------------------------- dunder
    def __len__(self) -> int:
        return len(self._edges)

    def __iter__(self) -> Iterator[Edge]:
        return iter(self._edges)

    def __contains__(self, vertex: Hashable) -> bool:
        return vertex in self._vertices

    def __repr__(self) -> str:
        kind = "directed" if self._directed else "undirected"
        return f"EdgeListGraph({kind}, |V|={len(self._vertices)}, |E|={len(self._edges)})"