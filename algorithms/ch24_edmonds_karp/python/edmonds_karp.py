"""Edmonds-Karp algorithm (CLRS 4th ed., Section 24.2) applied to a real problem: the maximum data
throughput (Gbit/s) between a data centre in Cyberjaya and one in Johor over a network of fibre links.

Edmonds-Karp is FORD-FULKERSON(G, s, t) in which every augmenting path is a *shortest* path (fewest
edges) in the residual network G_f, found by breadth-first search. The shortest-path distance from s
to every vertex never decreases from one augmentation to the next, and each edge can be critical at most
O(V) times, so there are O(VE) augmentations and the running time is O(VE^2).
Residual capacity: c_f(u, v) = c(u, v) - f(u, v) for an edge of G, and c_f(v, u) = f(u, v) for its reverse.
As in CLRS the network may not contain antiparallel edges; make_network() rejects them.

Shared conventions with the Java version, so both find the same paths: vertices are numbered by first
appearance in the file; edge i adds the forward residual arc (i, +1) to Adj[u_i] and the reverse arc
(i, -1) to Adj[v_i], in file order; BFS scans arcs in Adj order and the first arc to reach a vertex sets
its predecessor. dfs_path gives the plain Ford-Fulkerson variant for comparison.
"""
from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Set, Tuple

Arc = Tuple[int, int]                      # (edge index, +1 forward / -1 reverse)


@dataclass
class Network:
    names: List[str]
    edges: List[Tuple[int, int, int]]      # (u, v, capacity)
    adj: List[List[Arc]] = field(default_factory=list)

    def __post_init__(self):
        if not self.adj:
            self.adj = [[] for _ in self.names]
            for i, (u, v, _) in enumerate(self.edges):
                self.adj[u].append((i, +1))
                self.adj[v].append((i, -1))


def make_network(names: List[str], edges: List[Tuple[int, int, int]]) -> Network:
    seen = set()
    for u, v, c in edges:
        if u == v or c < 0 or (u, v) in seen or (v, u) in seen:
            raise ValueError("self-loop, negative capacity, parallel or antiparallel edge")
        seen.add((u, v))
    return Network(list(names), list(edges))


def residual(net: Network, f: List[int], arc: Arc) -> Tuple[int, int]:
    """(head vertex, residual capacity c_f) of a residual arc."""
    i, d = arc
    u, v, c = net.edges[i]
    return (v, c - f[i]) if d > 0 else (u, f[i])


def bfs_path(net: Network, f: List[int], s: int, t: int, dist: Optional[List[float]] = None) -> Optional[List[Arc]]:
    """A shortest s-t path in G_f (fewest arcs) by breadth-first search. Fills dist (BFS levels) if given."""
    n = len(net.names)
    d = [float("inf")] * n
    via: List[Optional[Arc]] = [None] * n                  # arc used to reach each vertex (the BFS tree)
    d[s] = 0
    q = deque([s])
    while q and d[t] == float("inf"):
        u = q.popleft()
        for arc in net.adj[u]:
            v, cf = residual(net, f, arc)
            if cf > 0 and d[v] == float("inf"):
                d[v] = d[u] + 1
                via[v] = arc
                q.append(v)
    if dist is not None:
        dist[:] = d
    if d[t] == float("inf"):
        return None
    path, v = [], t
    while v != s:
        arc = via[v]
        path.append(arc)
        i, dr = arc
        v = net.edges[i][0] if dr > 0 else net.edges[i][1]
    return path[::-1]


def dfs_path(net: Network, f: List[int], s: int, t: int) -> Optional[List[Arc]]:
    """First s-t path found by depth-first search (basic Ford-Fulkerson), for comparison."""
    seen = [False] * len(net.names)
    path: List[Arc] = []

    def visit(u: int) -> bool:
        if u == t:
            return True
        seen[u] = True
        for arc in net.adj[u]:
            v, cf = residual(net, f, arc)
            if cf > 0 and not seen[v]:
                path.append(arc)
                if visit(v):
                    return True
                path.pop()
        return False

    return path if visit(s) else None


def ford_fulkerson(net: Network, s: int, t: int, find_path: Callable = bfs_path,
                   on_step: Optional[Callable] = None) -> Tuple[int, List[int], List[Tuple[List[Arc], int]]]:
    """CLRS FORD-FULKERSON with a pluggable path finder; with bfs_path (the default) this is Edmonds-Karp.
    Returns (max-flow value, flow per edge, list of (augmenting path, c_f(p))).
    on_step(event, info, f): "path" (info = (p, cf, BFS levels)) before augmenting, "augment" after."""
    f = [0] * len(net.edges)                               # CLRS: (u, v).f = 0 for each edge
    augmentations = []
    while True:
        dist: List[float] = []
        p = find_path(net, f, s, t, dist) if find_path is bfs_path else find_path(net, f, s, t)
        if p is None:                                      # no augmenting path: f is maximum
            break
        cf = min(residual(net, f, a)[1] for a in p)        # CLRS: c_f(p)
        if on_step:
            on_step("path", (p, cf, dist), f)
        for i, d in p:
            if d > 0:
                f[i] += cf                                 # (u, v) in E: push more flow
            else:
                f[i] -= cf                                 # reverse arc: cancel flow on (v, u)
        augmentations.append((p, cf))
        if on_step:
            on_step("augment", (p, cf, dist), f)
    value = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if u == s) - \
        sum(f[i] for i, (u, v, _) in enumerate(net.edges) if v == s)
    return value, f, augmentations


def edmonds_karp(net: Network, s: int, t: int, on_step: Optional[Callable] = None):
    return ford_fulkerson(net, s, t, bfs_path, on_step)


def min_cut(net: Network, f: List[int], s: int) -> Tuple[Set[int], List[int]]:
    """S = vertices reachable from s in G_f; returns (S, indices of edges from S to V - S)."""
    S, stack = {s}, [s]
    while stack:
        u = stack.pop()
        for arc in net.adj[u]:
            v, cf = residual(net, f, arc)
            if cf > 0 and v not in S:
                S.add(v)
                stack.append(v)
    return S, [i for i, (u, v, _) in enumerate(net.edges) if u in S and v not in S]


def path_vertices(net: Network, s: int, p: List[Arc]) -> List[int]:
    out = [s]
    for i, d in p:
        u, v, _ = net.edges[i]
        out.append(v if d > 0 else u)
    return out


def load(path: Path) -> Network:
    names: List[str] = []
    idx: Dict[str, int] = {}
    edges = []

    def vid(x: str) -> int:
        if x not in idx:
            idx[x] = len(names)
            names.append(x)
        return idx[x]

    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            edges.append((vid(r["from"]), vid(r["to"]), int(r["gbps"])))
    return make_network(names, edges)


SOURCE, SINK = "CYB", "JHB"


def main() -> None:
    net = load(Path(__file__).resolve().parents[1] / "data" / "fibre_links.csv")
    s, t = net.names.index(SOURCE), net.names.index(SINK)
    value, f, aug = edmonds_karp(net, s, t)
    for k, (p, cf) in enumerate(aug, 1):
        print(f"Path {k} ({len(p)} links): {' -> '.join(net.names[v] for v in path_vertices(net, s, p))} (+{cf})")
    print("Flow:", ", ".join(f"{net.names[u]}->{net.names[v]} {f[i]}/{c}" for i, (u, v, c) in enumerate(net.edges)))
    S, cut = min_cut(net, f, s)
    print(f"Max throughput: {value} Gbit/s  Augmenting paths: {len(aug)}  "
          f"Min cut: {{{', '.join(net.names[v] for v in sorted(S))}}} -> "
          f"{', '.join(net.names[net.edges[i][0]] + '->' + net.names[net.edges[i][1]] for i in cut)} "
          f"capacity {sum(net.edges[i][2] for i in cut)}")


if __name__ == "__main__":
    main()
