"""Floyd-Warshall with a predecessor matrix (CLRS 4th ed., Section 23.2) applied to a real problem:
a truck travel-time matrix between all warehouses of a Klang Valley logistics network, with the
route behind every entry.

D^(k)[i][j] = least weight of an i -> j path whose intermediate vertices all lie in {0..k-1}.
Recurrence: d_ij = min(d_ij, d_ik + d_kj) for k = 0..n-1 (CLRS: k = 1..n).
Pi[i][j] = predecessor of j on a shortest i -> j path (None = NIL); when d_ij improves through k,
pi_ij becomes pi_kj. A negative diagonal entry at the end means a negative-weight cycle.
Indices are 0-based. The update is done in place on one matrix (CLRS Exercise 23.2-4).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

INF = 10 ** 9          # "no path"


@dataclass
class Graph:
    names: List[str]
    edges: List[Tuple[int, int, int]] = field(default_factory=list)

    def weight_matrix(self) -> List[List[int]]:
        n = len(self.names)
        W = [[0 if i == j else INF for j in range(n)] for i in range(n)]
        for u, v, w in self.edges:
            if u != v:
                W[u][v] = min(W[u][v], w)
            else:
                W[u][u] = min(W[u][u], w)
        return W


def floyd_warshall(W: List[List[int]], on_step: Optional[Callable] = None):
    """CLRS FLOYD-WARSHALL(W, n) plus the predecessor matrix Pi.
    Returns (D, Pi, updates) where updates[k] counts improved entries in round k.
    on_step("round", info) before each k; on_step("update", info) on each improvement."""
    n = len(W)
    D = [row[:] for row in W]                                      # CLRS: D^(0) = W
    Pi = [[i if i != j and W[i][j] < INF else None for j in range(n)] for i in range(n)]
    updates = []
    for k in range(n):                                             # CLRS: for k = 1 to n
        if on_step:
            on_step("round", {"k": k, "D": D, "Pi": Pi})
        count = 0
        for i in range(n):
            if D[i][k] >= INF:
                continue                                           # no i -> k path: nothing to gain
            for j in range(n):
                if D[k][j] >= INF:
                    continue
                cand = D[i][k] + D[k][j]
                if cand < D[i][j]:                                 # CLRS: d_ij = min(d_ij, d_ik + d_kj)
                    old = D[i][j]
                    D[i][j] = cand
                    Pi[i][j] = Pi[k][j]                            # CLRS: pi_ij = pi_kj
                    count += 1
                    if on_step:
                        on_step("update", {"k": k, "i": i, "j": j, "old": old, "new": cand, "D": D, "Pi": Pi})
        updates.append(count)
    return D, Pi, updates


def has_negative_cycle(D) -> bool:
    return any(D[i][i] < 0 for i in range(len(D)))


def path(Pi, i: int, j: int) -> Optional[List[int]]:
    """CLRS PRINT-ALL-PAIRS-SHORTEST-PATH(Pi, i, j), returning the vertex list (None if no path)."""
    if i == j:
        return [i]
    if Pi[i][j] is None:
        return None
    p = path(Pi, i, Pi[i][j])
    return None if p is None else p + [j]


def load(path_: Path) -> Graph:
    names: List[str] = []
    raw = []
    with open(path_, newline="") as f:
        for row in csv.DictReader(f):
            for x in (row["from"], row["to"]):
                if x not in names:
                    names.append(x)
            raw.append((row["from"], row["to"], int(row["minutes"])))
    return Graph(names, [(names.index(a), names.index(b), w) for a, b, w in raw])


def fmt(x: int) -> str:
    return "INF" if x >= INF else str(x)


def report(g: Graph) -> List[str]:
    D, Pi, updates = floyd_warshall(g.weight_matrix())
    N = g.names
    out = ["Truck minutes (row = from, column = to):", "      " + "".join(f"{v:>6}" for v in N)]
    for i, a in enumerate(N):
        out.append(f"{a:<6}" + "".join(f"{fmt(x):>6}" for x in D[i]))
    out.append("Predecessor matrix (last stop before the column warehouse, - = NIL):")
    out.append("      " + "".join(f"{v:>6}" for v in N))
    for i, a in enumerate(N):
        out.append(f"{a:<6}" + "".join(f"{('-' if p is None else N[p]):>6}" for p in Pi[i]))
    out.append("Improvements per round k: " + ", ".join(f"{N[k]}={c}" for k, c in enumerate(updates)))
    out.append("Negative cycle: " + ("yes" if has_negative_cycle(D) else "no"))
    for a, b in (("PKG", "KLIA"), ("KLIA", "SA")):
        i, j = N.index(a), N.index(b)
        out.append(f"Route {a} -> {b}: " + " -> ".join(N[v] for v in path(Pi, i, j)) + f" ({fmt(D[i][j])} min)")
    return out


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "warehouse_routes.csv")
    print("\n".join(report(g)))


if __name__ == "__main__":
    main()
