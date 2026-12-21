"""Strongly connected components (CLRS 4th ed., Section 20.5) applied to a real problem:
finding groups of bank accounts whose payments go round in circles, a money-laundering signal.

STRONGLY-CONNECTED-COMPONENTS(G):
  1. call DFS(G) to compute finish times u.f;
  2. compute the transpose G^T (every edge reversed);
  3. call DFS(G^T), taking vertices in its main loop in order of decreasing u.f;
  4. the vertices of each tree in the second depth-first forest form one SCC.
The SCCs come out in topological order of the component graph G^SCC.

Graph convention (shared with the Java version so both produce the same order):
vertices are numbered in order of first appearance in the edge file, the first DFS
visits them in that order, adjacency lists are in file order, and G^T is built by
scanning u = 0..n-1 and each adj[u] in order, appending u to adjT[v].
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

WHITE, GRAY, BLACK = 0, 1, 2


@dataclass
class Digraph:
    names: List[str] = field(default_factory=list)
    adj: List[List[int]] = field(default_factory=list)
    amount: Dict[Tuple[int, int], int] = field(default_factory=dict)

    def vertex(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
            self.adj.append([])
        return self.names.index(name)

    def add_edge(self, a: str, b: str, amount: int = 0) -> None:
        u, v = self.vertex(a), self.vertex(b)
        self.adj[u].append(v)
        self.amount[(u, v)] = self.amount.get((u, v), 0) + amount


def load(path: Path) -> Digraph:
    g = Digraph()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            g.add_edge(r["payer"], r["payee"], int(r["amount_rm"]))
    return g


def transpose(adj: List[List[int]]) -> List[List[int]]:
    """G^T: the same vertices with every edge reversed."""
    t: List[List[int]] = [[] for _ in adj]
    for u in range(len(adj)):
        for v in adj[u]:
            t[v].append(u)
    return t


def strongly_connected_components(adj: List[List[int]], on_step: Optional[Callable] = None):
    """CLRS STRONGLY-CONNECTED-COMPONENTS(G). Returns (components, f): components in the order the
    second DFS finds them (a topological order of G^SCC), each listed in discovery order; f = pass-1
    finish times. on_step(event, u, info) is an optional hook: events 'discover1', 'finish1',
    'transpose', 'root2', 'discover2', 'finish2', 'component'."""
    n = len(adj)
    color = [WHITE] * n
    f = [0] * n
    finished: List[int] = []                            # vertices in order of increasing finish time
    time = 0

    def visit1(u: int) -> None:                         # DFS-VISIT on G
        nonlocal time
        time += 1
        color[u] = GRAY
        if on_step:
            on_step("discover1", u, time)
        for v in adj[u]:
            if color[v] == WHITE:
                visit1(v)
        color[u] = BLACK
        time += 1
        f[u] = time
        finished.append(u)
        if on_step:
            on_step("finish1", u, time)

    for u in range(n):                                  # step 1: DFS(G)
        if color[u] == WHITE:
            visit1(u)

    adj_t = transpose(adj)                              # step 2: G^T
    if on_step:
        on_step("transpose", None, adj_t)

    color = [WHITE] * n
    components: List[List[int]] = []

    def visit2(u: int, comp: List[int]) -> None:        # DFS-VISIT on G^T
        color[u] = GRAY
        comp.append(u)
        if on_step:
            on_step("discover2", u, comp)
        for v in adj_t[u]:
            if color[v] == WHITE:
                visit2(v, comp)
        color[u] = BLACK
        if on_step:
            on_step("finish2", u, comp)

    for u in reversed(finished):                        # step 3: decreasing u.f
        if color[u] == WHITE:
            comp: List[int] = []
            if on_step:
                on_step("root2", u, comp)
            visit2(u, comp)
            components.append(comp)                     # step 4: one tree = one SCC
            if on_step:
                on_step("component", u, comp)
    return components, f


def internal_flow(g: Digraph, comp: List[int]) -> int:
    """Total amount paid along edges that stay inside one component."""
    inside = set(comp)
    return sum(a for (u, v), a in g.amount.items() if u in inside and v in inside)


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "payments.csv")
    comps, f = strongly_connected_components(g.adj)
    print("Finish times:", ", ".join(f"{g.names[v]} {f[v]}" for v in range(len(g.names))))
    print("Components:", " | ".join(",".join(g.names[v] for v in c) for c in comps))
    for c in comps:
        if len(c) > 1:
            names = ", ".join(sorted(g.names[v] for v in c))
            print(f"Circular group {names}: {len(c)} accounts, RM {internal_flow(g, c):,} cycled")


if __name__ == "__main__":
    main()
