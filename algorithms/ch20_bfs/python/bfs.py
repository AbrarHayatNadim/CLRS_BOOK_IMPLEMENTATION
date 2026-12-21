"""Breadth-first search (CLRS 4th ed., Section 20.2) applied to a real problem:
the fewest hops between interchange stations on a simplified Kuala Lumpur rail map.

BFS(G, s) colours every vertex WHITE, puts s in a FIFO queue Q and repeatedly
dequeues a vertex u, discovering each WHITE neighbour v with v.d = u.d + 1 and
v.pi = u. PRINT-PATH(G, s, v) then follows the pi pointers back to s.

Graph convention (shared with the Java version so both produce the same order):
vertices are numbered in order of first appearance in the edge file, and each
adjacency list is in the order the edges appear in the file.
"""
from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional

WHITE, GRAY, BLACK = 0, 1, 2


@dataclass
class Graph:
    names: List[str] = field(default_factory=list)
    adj: List[List[int]] = field(default_factory=list)
    lines: dict = field(default_factory=dict)          # (u, v) -> line name, for printing

    def vertex(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
            self.adj.append([])
        return self.names.index(name)

    def add_edge(self, a: str, b: str, line: str = "") -> None:
        u, v = self.vertex(a), self.vertex(b)
        self.adj[u].append(v)                          # undirected: both lists, file order
        self.adj[v].append(u)
        self.lines[(u, v)] = self.lines[(v, u)] = line


def load(path: Path) -> Graph:
    g = Graph()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            g.add_edge(r["from"], r["to"], r["line"])
    return g


def bfs(adj: List[List[int]], s: int, on_step: Optional[Callable] = None):
    """CLRS BFS(G, s). Returns (d, pi); d[v] is None and pi[v] is None when v is unreachable.
    on_step(event, u, v, queue, d, pi) is an optional hook: events 'start', 'dequeue', 'discover', 'skip', 'finish'."""
    n = len(adj)
    color = [WHITE] * n
    d: List[Optional[int]] = [None] * n                # None plays the role of infinity
    pi: List[Optional[int]] = [None] * n
    color[s], d[s] = GRAY, 0
    Q = deque([s])                                     # CLRS: ENQUEUE(Q, s)
    if on_step:
        on_step("start", s, None, Q, d, pi)
    while Q:
        u = Q.popleft()                                # CLRS: u = DEQUEUE(Q)
        if on_step:
            on_step("dequeue", u, None, Q, d, pi)
        for v in adj[u]:
            if color[v] == WHITE:                      # v discovered for the first time
                color[v], d[v], pi[v] = GRAY, d[u] + 1, u
                Q.append(v)                            # CLRS: ENQUEUE(Q, v)
                if on_step:
                    on_step("discover", u, v, Q, d, pi)
            elif on_step:
                on_step("skip", u, v, Q, d, pi)
        color[u] = BLACK
        if on_step:
            on_step("finish", u, None, Q, d, pi)
    return d, pi


def print_path(pi: List[Optional[int]], s: int, v: int) -> Optional[List[int]]:
    """CLRS PRINT-PATH(G, s, v), returning the vertices instead of printing; None if no path."""
    if v == s:
        return [s]
    if pi[v] is None:
        return None                                    # "no path from s to v exists"
    p = print_path(pi, s, pi[v])
    return None if p is None else p + [v]


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "kl_rail.csv")
    s = g.names.index("SEN")
    d, pi = bfs(g.adj, s)
    print("Hops from SEN:", ", ".join(f"{g.names[v]} {d[v]}" for v in range(len(g.names))))
    for target in ("TTW", "TRX"):
        p = print_path(pi, s, g.names.index(target))
        print(f"Route SEN -> {target}: " + " -> ".join(g.names[x] for x in p) + f" ({len(p) - 1} hops)")


if __name__ == "__main__":
    main()
