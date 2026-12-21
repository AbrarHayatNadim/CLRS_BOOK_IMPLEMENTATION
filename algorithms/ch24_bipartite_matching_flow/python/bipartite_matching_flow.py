"""Maximum bipartite matching via maximum flow (CLRS 4th ed., Section 24.3) applied to a real problem:
assign delivery drivers to the orders they are qualified for, serving as many orders as possible.

Construction (CLRS 24.3): from the bipartite graph G = (L ∪ R, E) build the flow network G' with a new
source s and sink t, an edge (s, l) for every l in L, the edge (l, r) for every (l, r) in E, and an edge
(r, t) for every r in R, all with capacity 1. Run FORD-FULKERSON on G'. By the integrality theorem the
maximum flow is integral, so every edge carries 0 or 1, and the edges (l, r) with flow 1 form a maximum
matching M with |M| = |f| (Corollary 24.11). Since |f| <= |L|, there are at most |L| augmentations of
O(V + E) each: O(VE) time.

Shared conventions with the Java version, so both find the same paths: vertex 0 is s, then L in file order
of first appearance, then R likewise, then t. Edges of G' are created as all (s, l), then the (l, r) in file
order, then all (r, t). Edge i adds the forward residual arc (i, +1) to Adj[u_i] and the reverse arc
(i, -1) to Adj[v_i]; DFS tries arcs in Adj order and stops at the first path to t.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

Arc = Tuple[int, int]                      # (edge index, +1 forward / -1 reverse)


@dataclass
class FlowNetwork:
    n: int
    edges: List[List[int]]                 # [u, v, capacity]
    adj: List[List[Arc]] = field(default_factory=list)

    def __post_init__(self):
        self.adj = [[] for _ in range(self.n)]
        for i, (u, v, _) in enumerate(self.edges):
            self.adj[u].append((i, +1))
            self.adj[v].append((i, -1))


def build_flow_network(nl: int, nr: int, pairs: List[Tuple[int, int]]) -> Tuple[FlowNetwork, int, int]:
    """G' for L = {0..nl-1}, R = {0..nr-1}: vertices s = 0, l -> 1 + l, r -> 1 + nl + r, t = 1 + nl + nr.
    Returns (network, s, t). Duplicate pairs are ignored."""
    s, t = 0, 1 + nl + nr
    edges = [[s, 1 + l, 1] for l in range(nl)]                         # (s, l), capacity 1
    seen = set()
    for l, r in pairs:
        if (l, r) not in seen:
            seen.add((l, r))
            edges.append([1 + l, 1 + nl + r, 1])                        # (l, r) in E, capacity 1
    edges += [[1 + nl + r, t, 1] for r in range(nr)]                   # (r, t), capacity 1
    return FlowNetwork(t + 1, edges), s, t


def residual(net: FlowNetwork, f: List[int], arc: Arc) -> Tuple[int, int]:
    i, d = arc
    u, v, c = net.edges[i]
    return (v, c - f[i]) if d > 0 else (u, f[i])


def dfs_path(net: FlowNetwork, f: List[int], s: int, t: int) -> Optional[List[Arc]]:
    seen = [False] * net.n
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


def ford_fulkerson(net: FlowNetwork, s: int, t: int, on_step: Optional[Callable] = None):
    """CLRS FORD-FULKERSON with DFS paths. Returns (|f|, f, list of augmenting paths).
    on_step(event, path, f): "path" before augmenting, "augment" after."""
    f = [0] * len(net.edges)
    paths = []
    while True:
        p = dfs_path(net, f, s, t)
        if p is None:
            break
        cf = min(residual(net, f, a)[1] for a in p)        # always 1 here: every capacity is 1
        if on_step:
            on_step("path", p, f)
        for i, d in p:
            f[i] += cf if d > 0 else -cf
        paths.append(p)
        if on_step:
            on_step("augment", p, f)
    return sum(f[i] for i, (u, _, _) in enumerate(net.edges) if u == s), f, paths


def maximum_matching(nl: int, nr: int, pairs: List[Tuple[int, int]], on_step: Optional[Callable] = None):
    """Return (matching as sorted list of (l, r), number of augmenting paths, network, flow)."""
    net, s, t = build_flow_network(nl, nr, pairs)
    value, f, paths = ford_fulkerson(net, s, t, on_step)
    M = sorted((u - 1, v - 1 - nl) for i, (u, v, _) in enumerate(net.edges)
               if 1 <= u <= nl and v != t and f[i] == 1)                # edges (l, r) carrying flow
    assert len(M) == value                                             # Corollary 24.11: |M| = |f|
    return M, len(paths), net, f


@dataclass
class Instance:
    drivers: List[str]
    orders: List[str]
    pairs: List[Tuple[int, int]]


def load(path: Path) -> Instance:
    drivers: List[str] = []
    orders: List[str] = []
    di: Dict[str, int] = {}
    oi: Dict[str, int] = {}
    pairs = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            d, o = r["driver"], r["order"]
            if d not in di:
                di[d] = len(drivers)
                drivers.append(d)
            if o not in oi:
                oi[o] = len(orders)
                orders.append(o)
            pairs.append((di[d], oi[o]))
    return Instance(drivers, orders, pairs)


def main() -> None:
    inst = load(Path(__file__).resolve().parents[1] / "data" / "qualified.csv")
    M, k, net, f = maximum_matching(len(inst.drivers), len(inst.orders), inst.pairs)
    print("Assignments:", ", ".join(f"{inst.drivers[l]}->{inst.orders[r]}" for l, r in M))
    matched_r = {r for _, r in M}
    left = [inst.orders[r] for r in range(len(inst.orders)) if r not in matched_r]
    print(f"Orders served: {len(M)} of {len(inst.orders)}  Augmenting paths: {k}  "
          f"Unserved: {', '.join(left) if left else 'none'}")


if __name__ == "__main__":
    main()
