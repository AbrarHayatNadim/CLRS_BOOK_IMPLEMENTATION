"""Shortest paths in a directed acyclic graph (CLRS 4th ed., Section 22.2) applied to a real
problem: the critical path (PERT) of a project to launch a new e-wallet feature.

DAG-SHORTEST-PATHS(G, w, s): topologically sort G (TOPOLOGICAL-SORT, Section 20.4, by DFS);
INITIALIZE-SINGLE-SOURCE(G, s); then for each vertex u in topological order, RELAX every edge
(u, v). Each edge is relaxed exactly once, so the running time is Theta(V + E), and negative
weights are fine because a DAG has no cycles at all.

PERT: milestones are vertices and tasks are edges weighted by their duration. The project
cannot finish before the LONGEST path from the start, the critical path. Negating every
duration turns longest into shortest: run DAG-SHORTEST-PATHS with w = -days, and the earliest
day a milestone can be reached is -d.

Shared conventions with the Java version: vertices are numbered by first appearance in the
file, adjacency lists are in file order, and DFS starts from vertices in number order, so both
produce the same topological order and the same predecessors.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

INF = math.inf


def topological_sort(adj: List[List[Tuple[int, int]]]) -> List[int]:
    """CLRS TOPOLOGICAL-SORT: DFS, and put each vertex at the front of a list when it finishes.
    Raises ValueError if a back edge shows that the graph has a cycle."""
    n = len(adj)
    color = [0] * n                                   # 0 white, 1 gray, 2 black
    order: List[int] = []

    def visit(u: int) -> None:                        # CLRS: DFS-VISIT (iterative, avoids recursion limits)
        stack = [(u, 0)]
        color[u] = 1
        while stack:
            x, i = stack.pop()
            if i < len(adj[x]):
                stack.append((x, i + 1))
                v = adj[x][i][0]
                if color[v] == 1:
                    raise ValueError("graph has a cycle: not a DAG")
                if color[v] == 0:
                    color[v] = 1
                    stack.append((v, 0))
            else:
                color[x] = 2
                order.append(x)                       # finished

    for u in range(n):
        if color[u] == 0:
            visit(u)
    order.reverse()                                   # decreasing finish time
    return order


def initialize_single_source(n: int, s: int):
    """CLRS: INITIALIZE-SINGLE-SOURCE(G, s)."""
    d: List[float] = [INF] * n
    pi: List[Optional[int]] = [None] * n
    d[s] = 0
    return d, pi


def relax(u: int, v: int, w: int, d, pi) -> bool:
    """CLRS: RELAX(u, v, w). Returns True if v.d improved."""
    if d[u] + w < d[v]:
        d[v] = d[u] + w
        pi[v] = u
        return True
    return False


def dag_shortest_paths(adj: List[List[Tuple[int, int]]], s: int, on_step: Optional[Callable] = None):
    """CLRS DAG-SHORTEST-PATHS(G, w, s). Returns (order, d, pi).
    on_step(event, info, d, pi) is an optional hook: events 'order' (info = topological order),
    'init', 'vertex' (info = u), 'relax' (info = (u, v, w, improved))."""
    order = topological_sort(adj)
    if on_step:
        on_step("order", order, None, None)
    d, pi = initialize_single_source(len(adj), s)
    if on_step:
        on_step("init", None, d, pi)
    for u in order:                                   # CLRS: for each u, in topological order
        if on_step:
            on_step("vertex", u, d, pi)
        for v, w in adj[u]:                           # CLRS: for each v in G.Adj[u]
            improved = relax(u, v, w, d, pi)
            if on_step:
                on_step("relax", (u, v, w, improved), d, pi)
    return order, d, pi


def path_to(pi, v: int) -> List[int]:
    p = []
    while v is not None:
        p.append(v)
        v = pi[v]
    return p[::-1]


# ------------------------------------------------------------------ real problem
@dataclass
class Project:
    names: List[str] = field(default_factory=list)
    adj: List[List[Tuple[int, int]]] = field(default_factory=list)   # adj[u] = [(v, days), ...], file order
    tasks: dict = field(default_factory=dict)                         # (u, v) -> task name

    def vertex(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
            self.adj.append([])
        return self.names.index(name)


def load(path: Path) -> Project:
    p = Project()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            u, v = p.vertex(r["from"]), p.vertex(r["to"])
            p.adj[u].append((v, int(r["days"])))
            p.tasks[(u, v)] = r["task"]
    return p


def critical_path(p: Project, start: str, finish: str):
    """Longest path = shortest path with negated durations. Returns (order, earliest, path)."""
    neg = [[(v, -days) for v, days in out] for out in p.adj]
    order, d, pi = dag_shortest_paths(neg, p.names.index(start))
    earliest = [None if x == INF else -x for x in d]
    return order, earliest, path_to(pi, p.names.index(finish))


def main() -> None:
    p = load(Path(__file__).resolve().parents[1] / "data" / "project_tasks.csv")
    order, earliest, path = critical_path(p, "S", "L")
    print(f"Tasks: {sum(map(len, p.adj))}, milestones: {len(p.names)}")
    print("Topological order: " + " ".join(p.names[u] for u in order))
    print("Earliest day: " + ", ".join(f"{p.names[v]} {earliest[v]}" for v in range(len(p.names))))
    print("Critical path: " + " -> ".join(p.names[v] for v in path) + f" ({earliest[path[-1]]} days)")
    print("Critical tasks: " + ", ".join(p.tasks[(a, b)] for a, b in zip(path, path[1:])))


if __name__ == "__main__":
    main()
