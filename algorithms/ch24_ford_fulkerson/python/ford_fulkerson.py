"""Ford-Fulkerson method (CLRS 4th ed., Section 24.2) applied to a real problem: how many truckloads
per day a factory in Penang can ship to the Johor port through a road network with capacity limits.

FORD-FULKERSON(G, s, t): set (u, v).f = 0 for every edge. While there is a path p from s to t in the
residual network G_f: c_f(p) = min residual capacity on p; for each edge (u, v) on p, if (u, v) is in E
then (u, v).f += c_f(p), else (v, u).f -= c_f(p) (cancel flow on the reverse edge).
Residual capacity: c_f(u, v) = c(u, v) - f(u, v) for an edge of G, and c_f(v, u) = f(u, v) for its reverse.

This version finds each augmenting path by depth-first search (the "basic" Ford-Fulkerson). With integer
capacities it runs in O(E |f*|) time, where f* is a maximum flow. As in CLRS the network may not contain
antiparallel edges (both (u, v) and (v, u)); load() rejects them.

Shared conventions with the Java version, so both find the same paths: vertices are numbered by first
appearance in the file; edge i adds the forward residual arc (i, +1) to Adj[u_i] and the reverse arc
(i, -1) to Adj[v_i], in file order; DFS tries arcs in Adj order and stops at the first path to t.
"""
from __future__ import annotations

import csv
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


def dfs_path(net: Network, f: List[int], s: int, t: int) -> Optional[List[Arc]]:
    """First s-t path in the residual network found by depth-first search, as a list of arcs."""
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


def ford_fulkerson(net: Network, s: int, t: int, find_path: Callable = dfs_path,
                   on_step: Optional[Callable] = None) -> Tuple[int, List[int], List[Tuple[List[Arc], int]]]:
    """Return (max-flow value, flow per edge, list of (augmenting path, c_f(p))).
    on_step(event, info, f) is an optional hook: events "path" (info = (p, cf)) and "augment" (same info)."""
    f = [0] * len(net.edges)                               # CLRS: (u, v).f = 0 for each edge
    augmentations = []
    while True:
        p = find_path(net, f, s, t)                        # CLRS: while there is a path p in G_f
        if p is None:
            break
        cf = min(residual(net, f, a)[1] for a in p)        # CLRS: c_f(p) = min c_f(u, v) on p
        if on_step:
            on_step("path", (p, cf), f)
        for i, d in p:
            if d > 0:
                f[i] += cf                                 # (u, v) in E: push more flow
            else:
                f[i] -= cf                                 # reverse arc: cancel flow on (v, u)
        augmentations.append((p, cf))
        if on_step:
            on_step("augment", (p, cf), f)
    value = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if u == s) - \
        sum(f[i] for i, (u, v, _) in enumerate(net.edges) if v == s)
    return value, f, augmentations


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
            edges.append((vid(r["from"]), vid(r["to"]), int(r["capacity"])))
    return make_network(names, edges)


SOURCE, SINK = "PEN", "JB"


def main() -> None:
    net = load(Path(__file__).resolve().parents[1] / "data" / "supply_network.csv")
    s, t = net.names.index(SOURCE), net.names.index(SINK)
    value, f, aug = ford_fulkerson(net, s, t)
    for k, (p, cf) in enumerate(aug, 1):
        print(f"Path {k}: {' -> '.join(net.names[v] for v in path_vertices(net, s, p))} (+{cf})")
    print("Flow:", ", ".join(f"{net.names[u]}->{net.names[v]} {f[i]}/{c}" for i, (u, v, c) in enumerate(net.edges)))
    S, cut = min_cut(net, f, s)
    print(f"Max flow: {value} truckloads/day  Augmenting paths: {len(aug)}  "
          f"Min cut: {{{', '.join(net.names[v] for v in sorted(S))}}} capacity {sum(net.edges[i][2] for i in cut)}")


if __name__ == "__main__":
    main()
