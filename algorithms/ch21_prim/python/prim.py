"""Prim's minimum-spanning-tree algorithm (CLRS 4th ed., Section 21.2) applied to a real
problem: planning power lines from the Seremban substation so that 8 towns in Negeri
Sembilan are all connected with the least total line length.

MST-PRIM(G, w, r): every vertex gets key = infinity and pi = NIL, except r.key = 0; all
vertices go into a min-priority queue Q. Repeatedly u = EXTRACT-MIN(Q); for each neighbour
v still in Q with w(u, v) < v.key, set v.pi = u and DECREASE-KEY(Q, v, w(u, v)).
Q is a binary min-heap with a position index, so DECREASE-KEY is O(lg V) (CLRS 6.5).

Tie-break (shared with the Java version): the heap orders by (key, vertex index), and
vertices are numbered in order of first appearance in the file, with adjacency lists in
file order, so both implementations extract vertices in exactly the same order.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

INF = math.inf


class MinHeap:
    """Binary min-heap of vertices ordered by (key[v], v), with pos[v] for DECREASE-KEY."""

    def __init__(self, key: List[float]):
        self.key = key
        self.a: List[int] = []
        self.pos: List[int] = [-1] * len(key)           # -1: not in the heap

    def _less(self, i: int, j: int) -> bool:
        x, y = self.a[i], self.a[j]
        return (self.key[x], x) < (self.key[y], y)

    def _swap(self, i: int, j: int) -> None:
        self.a[i], self.a[j] = self.a[j], self.a[i]
        self.pos[self.a[i]], self.pos[self.a[j]] = i, j

    def _up(self, i: int) -> None:
        while i > 0 and self._less(i, (i - 1) // 2):
            self._swap(i, (i - 1) // 2)
            i = (i - 1) // 2

    def _down(self, i: int) -> None:                    # CLRS: MIN-HEAPIFY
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

    def insert(self, v: int) -> None:                   # CLRS: MIN-HEAP-INSERT
        self.a.append(v)
        self.pos[v] = len(self.a) - 1
        self._up(len(self.a) - 1)

    def extract_min(self) -> int:                       # CLRS: MIN-HEAP-EXTRACT-MIN
        top = self.a[0]
        self._swap(0, len(self.a) - 1)
        self.a.pop()
        self.pos[top] = -1
        if self.a:
            self._down(0)
        return top

    def decrease_key(self, v: int, k: float) -> None:   # CLRS: MIN-HEAP-DECREASE-KEY
        self.key[v] = k
        self._up(self.pos[v])

    def __contains__(self, v: int) -> bool:
        return self.pos[v] != -1

    def __len__(self) -> int:
        return len(self.a)


@dataclass
class Graph:
    names: List[str] = field(default_factory=list)
    adj: List[List[Tuple[int, int]]] = field(default_factory=list)   # adj[u] = [(v, w), ...] in file order

    def vertex(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
            self.adj.append([])
        return self.names.index(name)

    def add_edge(self, a: str, b: str, w: int) -> None:
        u, v = self.vertex(a), self.vertex(b)
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))


def load(path: Path) -> Graph:
    g = Graph()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            g.add_edge(r["from"], r["to"], int(r["km"]))
    return g


def mst_prim(adj: List[List[Tuple[int, int]]], r: int, on_step: Optional[Callable] = None):
    """CLRS MST-PRIM(G, w, r). Returns (order, key, pi): vertices in extraction order, and the
    final key and parent of each; the tree edges are (pi[v], v) for v != r with pi[v] not None.
    on_step(event, u, v, key, pi, Q) is an optional hook: events 'extract', 'decrease', 'keep'."""
    n = len(adj)
    key: List[float] = [INF] * n
    pi: List[Optional[int]] = [None] * n
    key[r] = 0
    Q = MinHeap(key)
    for u in range(n):
        Q.insert(u)
    order = []
    while len(Q):
        u = Q.extract_min()                             # CLRS: u = EXTRACT-MIN(Q)
        order.append(u)
        if on_step:
            on_step("extract", u, None, key, pi, Q)
        for v, w in adj[u]:
            if v in Q and w < key[v]:                   # a lighter edge into v
                pi[v] = u
                Q.decrease_key(v, w)                    # CLRS: DECREASE-KEY(Q, v, w(u, v))
                if on_step:
                    on_step("decrease", u, v, key, pi, Q)
            elif v in Q and on_step:
                on_step("keep", u, v, key, pi, Q)
    return order, key, pi


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "power_lines.csv")
    order, key, pi = mst_prim(g.adj, g.names.index("SBN"))
    lines = [(pi[v], v, key[v]) for v in order if pi[v] is not None]
    print("Power lines:", ", ".join(f"{g.names[u]}-{g.names[v]} {w}" for u, v, w in lines))
    print(f"Total: {sum(w for *_, w in lines)} km, {len(lines)} lines")


if __name__ == "__main__":
    main()
