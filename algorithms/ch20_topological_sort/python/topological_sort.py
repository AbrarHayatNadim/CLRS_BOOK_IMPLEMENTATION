"""Topological sort (CLRS 4th ed., Section 20.4) applied to a real problem:
ordering a bank's nightly ETL jobs so that every job runs after the jobs it depends on.

TOPOLOGICAL-SORT(G): call DFS(G) to compute finish times v.f; as each vertex
finishes, insert it onto the front of a linked list; return the list.
Vertices then appear in decreasing order of finish time, and every edge (u, v)
has u before v (Theorem 20.12). The CLRS procedure assumes a DAG; here a gray
target (a back edge) raises CycleError, since a cycle has no valid order.

Graph convention (shared with the Java version so both produce the same order):
vertices are numbered in order of first appearance in the edge file, the outer
loop of DFS visits them in that order, and each adjacency list is in file order.
"""
from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional

WHITE, GRAY, BLACK = 0, 1, 2


class CycleError(ValueError):
    """Raised when the graph has a cycle, so no topological order exists."""


@dataclass
class Digraph:
    names: List[str] = field(default_factory=list)
    adj: List[List[int]] = field(default_factory=list)

    def vertex(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
            self.adj.append([])
        return self.names.index(name)

    def add_edge(self, a: str, b: str) -> None:
        u, v = self.vertex(a), self.vertex(b)
        self.adj[u].append(v)


def load(path: Path) -> Digraph:
    g = Digraph()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            g.add_edge(r["before"], r["after"])
    return g


def topological_sort(adj: List[List[int]], on_step: Optional[Callable] = None):
    """CLRS TOPOLOGICAL-SORT(G). Returns (order, d, f). on_step(event, u, v, order, d, f) is an
    optional hook: events 'discover', 'seen' (edge to an already finished vertex), 'finish'."""
    n = len(adj)
    color = [WHITE] * n
    d, f = [0] * n, [0] * n
    order: deque = deque()                              # the linked list, built from the front
    time = 0

    def visit(u: int) -> None:                          # CLRS: DFS-VISIT(G, u)
        nonlocal time
        time += 1
        d[u] = time
        color[u] = GRAY
        if on_step:
            on_step("discover", u, None, order, d, f)
        for v in adj[u]:
            if color[v] == WHITE:
                visit(v)
            elif color[v] == GRAY:                      # back edge: u depends on its own ancestor
                raise CycleError(f"cycle through vertices {v} and {u}")
            elif on_step:
                on_step("seen", u, v, order, d, f)
        color[u] = BLACK
        time += 1
        f[u] = time
        order.appendleft(u)                             # CLRS: insert u onto the front of the list
        if on_step:
            on_step("finish", u, None, order, d, f)

    for u in range(n):
        if color[u] == WHITE:
            visit(u)
    return list(order), d, f


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "etl_jobs.csv")
    order, d, f = topological_sort(g.adj)
    print("Run order:", ", ".join(g.names[v] for v in order))
    print("Finish times:", ", ".join(f"{g.names[v]} {f[v]}" for v in range(len(g.names))))


if __name__ == "__main__":
    main()
