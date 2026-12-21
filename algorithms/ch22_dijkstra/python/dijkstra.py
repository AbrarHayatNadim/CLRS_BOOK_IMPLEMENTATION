"""Dijkstra's algorithm (CLRS 4th ed., Section 22.3) applied to a real problem: the fastest
delivery routes from a parcel hub in Shah Alam to drop-off areas across the Klang Valley.

DIJKSTRA(G, w, s): INITIALIZE-SINGLE-SOURCE(G, s); S = empty; insert every vertex into a
min-priority queue Q keyed by d. While Q is not empty: u = EXTRACT-MIN(Q), add u to S, and for
each v in G.Adj[u], RELAX(u, v, w); if that lowered v.d, DECREASE-KEY(Q, v, v.d).
All weights must be non-negative. With a binary heap the running time is O((V + E) lg V).

Shared conventions with the Java version, so both settle vertices in the same order: the heap
orders by (d, vertex number); vertices are numbered by first appearance in the file; each road
is two-way and adds v to Adj[u] and then u to Adj[v], in file order.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

INF = math.inf


class MinHeap:
    """Binary min-heap of vertices ordered by (d[v], v), with pos[v] for DECREASE-KEY (CLRS 6.5)."""

    def __init__(self, d: List[float]):
        self.d = d
        self.a: List[int] = []
        self.pos: List[int] = [-1] * len(d)               # -1: not in the heap

    def _less(self, i: int, j: int) -> bool:
        x, y = self.a[i], self.a[j]
        return (self.d[x], x) < (self.d[y], y)

    def _swap(self, i: int, j: int) -> None:
        self.a[i], self.a[j] = self.a[j], self.a[i]
        self.pos[self.a[i]], self.pos[self.a[j]] = i, j

    def _up(self, i: int) -> None:
        while i > 0 and self._less(i, (i - 1) // 2):
            self._swap(i, (i - 1) // 2)
            i = (i - 1) // 2

    def _down(self, i: int) -> None:                      # CLRS: MIN-HEAPIFY
        n = len(self.a)
        while True:
            l, r, m = 2 * i + 1, 2 * i + 2, i
            if l < n and self._less(l, m):
                m = l
            if r < n and self._less(r, m):
                m = r
            if m == i:
                return
            self._swap(i, m)
            i = m

    def insert(self, v: int) -> None:                     # CLRS: MIN-HEAP-INSERT
        self.a.append(v)
        self.pos[v] = len(self.a) - 1
        self._up(len(self.a) - 1)

    def extract_min(self) -> int:                         # CLRS: MIN-HEAP-EXTRACT-MIN
        top = self.a[0]
        self._swap(0, len(self.a) - 1)
        self.a.pop()
        self.pos[top] = -1
        if self.a:
            self._down(0)
        return top

    def decrease_key(self, v: int) -> None:               # CLRS: MIN-HEAP-DECREASE-KEY (d[v] already lowered)
        self._up(self.pos[v])

    def __contains__(self, v: int) -> bool:
        return self.pos[v] != -1

    def __len__(self) -> int:
        return len(self.a)


def initialize_single_source(n: int, s: int):
    """CLRS: INITIALIZE-SINGLE-SOURCE(G, s)."""
    d: List[float] = [INF] * n
    pi: List[Optional[int]] = [None] * n
    d[s] = 0
    return d, pi


def relax(u: int, v: int, w: float, d, pi) -> bool:
    """CLRS: RELAX(u, v, w). Returns True if v.d improved."""
    if d[u] + w < d[v]:
        d[v] = d[u] + w
        pi[v] = u
        return True
    return False


def dijkstra(adj: List[List[Tuple[int, int]]], s: int, on_step: Optional[Callable] = None):
    """CLRS DIJKSTRA(G, w, s). Returns (order, d, pi): vertices in the order they were settled.
    on_step(event, info, d, pi, Q) is an optional hook: 'extract' (info = u), 'relax' (info = (u, v, w, improved))."""
    if any(w < 0 for out in adj for _, w in out):
        raise ValueError("Dijkstra needs non-negative edge weights")
    d, pi = initialize_single_source(len(adj), s)
    Q = MinHeap(d)
    for u in range(len(adj)):                             # CLRS: for each vertex u: INSERT(Q, u)
        Q.insert(u)
    order = []                                            # CLRS: the set S, in insertion order
    while len(Q):
        u = Q.extract_min()                               # CLRS: u = EXTRACT-MIN(Q)
        order.append(u)                                   # CLRS: S = S + {u}
        if on_step:
            on_step("extract", u, d, pi, Q)
        for v, w in adj[u]:                               # CLRS: for each vertex v in G.Adj[u]
            improved = relax(u, v, w, d, pi)
            if improved:
                Q.decrease_key(v)                         # CLRS: DECREASE-KEY(Q, v, v.d)
            if on_step:
                on_step("relax", (u, v, w, improved), d, pi, Q)
    return order, d, pi


def path_to(pi, v: int) -> List[int]:
    p = []
    while v is not None:
        p.append(v)
        v = pi[v]
    return p[::-1]


# ------------------------------------------------------------------ real problem
@dataclass
class RoadMap:
    names: List[str] = field(default_factory=list)
    adj: List[List[Tuple[int, int]]] = field(default_factory=list)

    def vertex(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
            self.adj.append([])
        return self.names.index(name)


def load(path: Path) -> RoadMap:
    g = RoadMap()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            u, v = g.vertex(r["from"]), g.vertex(r["to"])
            m = int(r["minutes"])
            g.adj[u].append((v, m))                       # two-way road
            g.adj[v].append((u, m))
    return g


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "roads.csv")
    s = g.names.index("SA")
    order, d, pi = dijkstra(g.adj, s)
    print(f"Hub: SA, places: {len(g.names)}, two-way roads: {sum(map(len, g.adj)) // 2}")
    print("Settled order: " + " ".join(g.names[u] for u in order))
    print("Fastest minutes from SA: " + ", ".join(f"{g.names[v]} {d[v]}" for v in range(len(g.names))))
    route = path_to(pi, g.names.index("CH"))
    print("Route to CH: " + " -> ".join(g.names[v] for v in route) + f" ({d[route[-1]]} min)")


if __name__ == "__main__":
    main()
