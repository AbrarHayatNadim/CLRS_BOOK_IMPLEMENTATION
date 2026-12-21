"""Kruskal's minimum-spanning-tree algorithm (CLRS 4th ed., Section 21.2) applied to a real
problem: laying fibre-optic cable so that 8 district towns around Dhaka are all connected
with the least total trench length.

MST-KRUSKAL(G, w): MAKE-SET(v) for every vertex; sort the edges into monotonically
increasing order by weight; for each edge (u, v) in that order, if FIND-SET(u) differs
from FIND-SET(v), add (u, v) to A and UNION(u, v). The sets are a disjoint-set forest
with union by rank and path compression (CLRS 19.3).

Tie-break (shared with the Java version): edges of equal weight keep their file order
(a stable sort), so both implementations accept exactly the same edges.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Edge = Tuple[int, int, int]                              # (u, v, weight)


class DisjointSet:
    """Disjoint-set forest (CLRS 19.3): union by rank + path compression."""

    def __init__(self, n: int):
        self.p = list(range(n))                          # MAKE-SET(x): x.p = x, x.rank = 0
        self.rank = [0] * n

    def find_set(self, x: int) -> int:                   # CLRS: FIND-SET(x), with path compression
        if self.p[x] != x:
            self.p[x] = self.find_set(self.p[x])
        return self.p[x]

    def union(self, x: int, y: int) -> None:             # CLRS: UNION(x, y) = LINK(FIND-SET(x), FIND-SET(y))
        x, y = self.find_set(x), self.find_set(y)
        if self.rank[x] > self.rank[y]:
            self.p[y] = x
        else:
            self.p[x] = y
            if self.rank[x] == self.rank[y]:
                self.rank[y] += 1


@dataclass
class Network:
    names: List[str]
    edges: List[Edge]                                    # in file order


def load(path: Path) -> Network:
    names: List[str] = []
    edges: List[Edge] = []

    def idx(s: str) -> int:
        if s not in names:
            names.append(s)
        return names.index(s)

    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            edges.append((idx(r["from"]), idx(r["to"]), int(r["km"])))
    return Network(names, edges)


def mst_kruskal(n: int, edges: List[Edge], on_step: Optional[Callable] = None) -> List[Edge]:
    """CLRS MST-KRUSKAL. Returns the chosen edges (a minimum spanning forest if G is disconnected).
    on_step(event, edge, ds) is an optional hook: events 'sorted', 'accept', 'reject'."""
    A: List[Edge] = []
    ds = DisjointSet(n)
    order = sorted(edges, key=lambda e: e[2])           # stable: equal weights keep file order
    if on_step:
        on_step("sorted", order, ds)
    for e in order:
        u, v, _ = e
        if ds.find_set(u) != ds.find_set(v):             # different trees: safe edge
            A.append(e)
            if on_step:
                on_step("accept", e, ds)                 # hook sees the sets before the union
            ds.union(u, v)
        elif on_step:
            on_step("reject", e, ds)                     # same tree: would close a cycle
    return A


def main() -> None:
    net = load(Path(__file__).resolve().parents[1] / "data" / "fibre_routes.csv")
    A = mst_kruskal(len(net.names), net.edges)
    print("Fibre links:", ", ".join(f"{net.names[u]}-{net.names[v]} {w}" for u, v, w in A))
    print(f"Total: {sum(w for *_, w in A)} km of {sum(w for *_, w in net.edges)} km candidate routes, {len(A)} links")


if __name__ == "__main__":
    main()
