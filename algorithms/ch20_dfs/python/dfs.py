"""Depth-first search (CLRS 4th ed., Section 20.3) applied to a real problem:
finding circular imports between the modules of a payment-reconciliation service.

DFS(G) runs DFS-VISIT(G, u) from every WHITE vertex in turn. DFS-VISIT stamps the
discovery time u.d, explores each edge (u, v), and stamps the finish time u.f.
Each edge is classified when it is first explored (CLRS 20.3, "Classification of edges"):
  v WHITE -> tree edge;  v GRAY -> back edge (a cycle!);
  v BLACK and u.d < v.d -> forward edge;  v BLACK and u.d > v.d -> cross edge.
A directed graph is acyclic exactly when DFS finds no back edge (Lemma 20.11).

Graph convention (shared with the Java version so both produce the same order):
vertices are numbered in order of first appearance in the edge file, the outer
loop of DFS visits them in that order, and each adjacency list is in file order.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

WHITE, GRAY, BLACK = 0, 1, 2
TREE, BACK, FORWARD, CROSS = "tree", "back", "forward", "cross"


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
            g.add_edge(r["module"], r["imports"])
    return g


@dataclass
class DfsResult:
    d: List[int]
    f: List[int]
    pi: List[Optional[int]]
    edges: List[Tuple[int, int, str]]                   # (u, v, kind) in the order explored


def dfs(adj: List[List[int]], on_step: Optional[Callable] = None) -> DfsResult:
    """CLRS DFS(G) with edge classification. on_step(event, u, v, kind, res) is an optional hook:
    events 'root', 'discover', 'edge', 'finish'."""
    n = len(adj)
    color = [WHITE] * n
    res = DfsResult([0] * n, [0] * n, [None] * n, [])
    time = 0

    def visit(u: int) -> None:                          # CLRS: DFS-VISIT(G, u)
        nonlocal time
        time += 1
        res.d[u] = time                                 # u.d = time
        color[u] = GRAY
        if on_step:
            on_step("discover", u, None, None, res)
        for v in adj[u]:                                # explore each edge (u, v)
            if color[v] == WHITE:
                kind = TREE
            elif color[v] == GRAY:
                kind = BACK
            else:
                kind = FORWARD if res.d[u] < res.d[v] else CROSS
            res.edges.append((u, v, kind))
            if on_step:
                on_step("edge", u, v, kind, res)
            if kind == TREE:
                res.pi[v] = u
                visit(v)
        color[u] = BLACK
        time += 1
        res.f[u] = time                                 # u.f = time
        if on_step:
            on_step("finish", u, None, None, res)

    for u in range(n):                                  # CLRS: for each vertex u in G.V
        if color[u] == WHITE:
            if on_step:
                on_step("root", u, None, None, res)
            visit(u)
    return res


def cycles(res: DfsResult) -> List[List[int]]:
    """For every back edge (u, v), the cycle v -> ... -> u -> v read from the tree path (pi pointers)."""
    out = []
    for u, v, kind in res.edges:
        if kind == BACK:
            path = [u]
            while path[-1] != v:
                path.append(res.pi[path[-1]])
            out.append(path[::-1] + [v])
    return out


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "imports.csv")
    res = dfs(g.adj)
    print("Times d/f:", ", ".join(f"{g.names[v]} {res.d[v]}/{res.f[v]}" for v in range(len(g.names))))
    counts = {k: sum(1 for e in res.edges if e[2] == k) for k in (TREE, BACK, FORWARD, CROSS)}
    print("Edges:", ", ".join(f"{k} {c}" for k, c in counts.items()))
    for c in cycles(res):
        print("Circular import: " + " -> ".join(g.names[x] for x in c))


if __name__ == "__main__":
    main()
