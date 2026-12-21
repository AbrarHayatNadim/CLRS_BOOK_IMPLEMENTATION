"""Johnson's algorithm (CLRS 4th ed., Section 23.3) applied to a real problem: all-pairs net
freight costs between Malaysian hubs when some lanes pay a backhaul rebate (negative cost).

JOHNSON(G, w):
  1. Build G' = G plus a new vertex s with a 0-weight edge s -> v for every v.
  2. BELLMAN-FORD(G', w, s): h(v) = delta(s, v); report a negative-weight cycle if one exists.
  3. Reweight every edge: w'(u, v) = w(u, v) + h(u) - h(v) >= 0 (triangle inequality).
  4. DIJKSTRA(G, w', u) from every u; then D[u][v] = delta'(u, v) - h(u) + h(v).
Reweighting changes every u -> v path's weight by the same h(u) - h(v), so shortest paths are kept.
Indices are 0-based. Dijkstra uses a binary heap ordered by (distance, vertex).
"""
from __future__ import annotations

import csv
import heapq
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

INF = 10 ** 9          # "no path"


class NegativeCycleError(ValueError):
    pass


@dataclass
class Graph:
    names: List[str]
    edges: List[Tuple[int, int, int]] = field(default_factory=list)   # (u, v, w) in file order


def bellman_ford(n: int, edges, s: int) -> Optional[List[int]]:
    """CLRS BELLMAN-FORD(G, w, s): distances from s, or None if a negative cycle is reachable."""
    d = [INF] * n
    d[s] = 0                                                  # INITIALIZE-SINGLE-SOURCE
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] < INF and d[u] + w < d[v]:                # RELAX(u, v, w)
                d[v] = d[u] + w
                changed = True
        if not changed:                                       # optional early exit: nothing can change any more
            break
    for u, v, w in edges:
        if d[u] < INF and d[u] + w < d[v]:
            return None
    return d


def dijkstra(n: int, adj, s: int, on_extract: Optional[Callable] = None):
    """CLRS DIJKSTRA(G, w', s) with a binary heap (lazy deletion). Weights must be >= 0.
    Returns (d, pi)."""
    d = [INF] * n
    pi: List[Optional[int]] = [None] * n
    d[s] = 0
    done = [False] * n
    pq = [(0, s)]
    while pq:
        du, u = heapq.heappop(pq)                             # EXTRACT-MIN
        if done[u]:
            continue
        done[u] = True
        if on_extract:
            on_extract(u, d)
        for v, w in adj[u]:
            if du + w < d[v]:                                 # RELAX(u, v, w')
                d[v] = du + w
                pi[v] = u
                heapq.heappush(pq, (d[v], v))
    return d, pi


def johnson(n: int, edges, on_step: Optional[Callable] = None):
    """CLRS JOHNSON. Returns (D, Pi, h, reweighted) or raises NegativeCycleError.
    Pi[u][v] = predecessor of v on a cheapest u -> v route (None = NIL)."""
    s = n                                                      # the new vertex
    gp = list(edges) + [(s, v, 0) for v in range(n)]          # G' = G + s
    h = bellman_ford(n + 1, gp, s)
    if h is None:
        raise NegativeCycleError("the input graph contains a negative-weight cycle")
    h = h[:n]
    if on_step:
        on_step("h", {"h": h})
    rew = [(u, v, w, w + h[u] - h[v]) for u, v, w in edges]   # w'(u, v) = w + h(u) - h(v)
    if on_step:
        on_step("reweight", {"h": h, "edges": rew})
    adj = [[] for _ in range(n)]
    for u, v, _, w2 in rew:
        adj[u].append((v, w2))
    D = [[INF] * n for _ in range(n)]
    Pi: List[List[Optional[int]]] = []
    for u in range(n):
        order = []
        dp, pi = dijkstra(n, adj, u, on_extract=lambda x, d: order.append((x, d[x])))
        for v in range(n):
            if dp[v] < INF:
                D[u][v] = dp[v] - h[u] + h[v]                  # d_uv = delta'(u, v) - h(u) + h(v)
        Pi.append(pi)
        if on_step:
            on_step("row", {"u": u, "dprime": dp, "D": D[u][:], "order": order, "pi": pi})
    return D, Pi, h, rew


def route(Pi, u: int, v: int) -> Optional[List[int]]:
    if u == v:
        return [u]
    p = []
    x = v
    while x is not None and x != u:
        p.append(x)
        x = Pi[u][x]
    if x is None:
        return None
    return [u] + p[::-1]


def load(path: Path) -> Graph:
    names: List[str] = []
    raw = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            for x in (row["from"], row["to"]):
                if x not in names:
                    names.append(x)
            raw.append((row["from"], row["to"], int(row["cost"])))
    return Graph(names, [(names.index(a), names.index(b), w) for a, b, w in raw])


def fmt(x: int) -> str:
    return "INF" if x >= INF else str(x)


def report(g: Graph) -> List[str]:
    N, n = g.names, len(g.names)
    D, Pi, h, rew = johnson(n, g.edges)
    out = ["Potentials h(v) from Bellman-Ford: " + " ".join(f"{N[v]}={h[v]}" for v in range(n)),
           "Reweighted lanes w' = w + h(u) - h(v):"]
    for u, v, w, w2 in rew:
        out.append(f"  {N[u]}->{N[v]}: {w} -> {w2}")
    out.append("Cheapest net cost in RM hundreds (row = from, column = to):")
    out.append("     " + "".join(f"{v:>5}" for v in N))
    for i in range(n):
        out.append(f"{N[i]:<5}" + "".join(f"{fmt(x):>5}" for x in D[i]))
    i, j = min(((i, j) for i in range(n) for j in range(n) if i != j), key=lambda p: (D[p[0]][p[1]], p))
    out.append(f"Best rebate route: {' -> '.join(N[x] for x in route(Pi, i, j))} ({fmt(D[i][j])})")
    return out


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "freight_lanes.csv")
    print("\n".join(report(g)))


if __name__ == "__main__":
    main()
