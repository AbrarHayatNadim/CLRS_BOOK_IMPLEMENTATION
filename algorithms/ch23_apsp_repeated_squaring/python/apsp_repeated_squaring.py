"""All-pairs shortest paths by repeated squaring (CLRS 4th ed., Section 23.1) applied to a
real problem: a peak-hour travel-time table between every pair of towns in the Klang Valley.

L^(r)[i][j] = least weight of a path from i to j that uses at most r edges.
EXTEND-SHORTEST-PATHS(L, W) computes L^(r+1) from L^(r) with a "min-plus" matrix product:
    L'[i][j] = min over k of (L[i][k] + W[k][j]).
SLOW-APSP calls it n - 2 times (L^(1) = W, ..., L^(n-1)); FASTER-APSP squares instead,
L^(2) = L^(1)*L^(1), L^(4) = L^(2)*L^(2), ..., needing only ceil(lg(n - 1)) products.
Assumes no negative-weight cycle. Indices are 0-based (CLRS uses 1..n).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional

INF = 10 ** 9          # "no path"; every real distance is far below this
Matrix = List[List[int]]


@dataclass
class Stats:
    products: int = 0      # calls of EXTEND-SHORTEST-PATHS
    steps: int = 0         # inner min-plus steps (n^3 per call)


@dataclass
class Graph:
    names: List[str]
    edges: List[tuple] = field(default_factory=list)   # (u, v, w)

    def weight_matrix(self) -> Matrix:
        n = len(self.names)
        W = [[0 if i == j else INF for j in range(n)] for i in range(n)]
        for u, v, w in self.edges:
            W[u][v] = min(W[u][v], w)
        return W


def add(a: int, b: int) -> int:
    """a + b, with INF absorbing (so INF + x stays INF)."""
    return INF if a >= INF or b >= INF else a + b


def extend_shortest_paths(L: Matrix, W: Matrix, stats: Optional[Stats] = None,
                          on_step: Optional[Callable] = None) -> Matrix:
    """CLRS: EXTEND-SHORTEST-PATHS(L, W, L', n). Returns L' with L'[i][j] = min_k L[i][k] + W[k][j].
    on_step("cell", info) fires after each entry (i, j) is final; info has i, j, k (best k), value."""
    n = len(L)
    Lp = [[INF] * n for _ in range(n)]                       # CLRS: l'_ij = infinity
    for i in range(n):
        for j in range(n):
            best_k = -1
            for k in range(n):
                if stats:
                    stats.steps += 1
                cand = add(L[i][k], W[k][j])
                if cand < Lp[i][j]:                          # CLRS: l'_ij = min(l'_ij, l_ik + w_kj)
                    Lp[i][j] = cand
                    best_k = k
            if on_step:
                on_step("cell", {"i": i, "j": j, "k": best_k, "value": Lp[i][j], "old": L[i][j]})
    if stats:
        stats.products += 1
    return Lp


def slow_apsp(W: Matrix, stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> Matrix:
    """CLRS: SLOW-APSP(W, L^(0), n). L^(1) = W, then L^(r) = EXTEND(L^(r-1), W) for r = 2..n-1."""
    n = len(W)
    L = [row[:] for row in W]
    if on_step:
        on_step("matrix", {"r": 1, "L": L})
    for r in range(2, n):
        L = extend_shortest_paths(L, W, stats, on_step)
        if on_step:
            on_step("matrix", {"r": r, "L": L})
    return L


def faster_apsp(W: Matrix, stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> Matrix:
    """CLRS: FASTER-APSP(W, n). Square L until it covers paths of at least n - 1 edges."""
    n = len(W)
    L = [row[:] for row in W]
    r = 1
    if on_step:
        on_step("matrix", {"r": r, "L": L})
    while r < n - 1:
        L = extend_shortest_paths(L, L, stats, on_step)      # L^(2r) = L^(r) "times" L^(r)
        r *= 2
        if on_step:
            on_step("matrix", {"r": r, "L": L})
    return L


def load(path: Path) -> Graph:
    names: List[str] = []
    raw = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            for x in (row["from"], row["to"]):
                if x not in names:
                    names.append(x)
            raw.append((row["from"], row["to"], int(row["minutes"])))
    return Graph(names, [(names.index(a), names.index(b), w) for a, b, w in raw])


def fmt(x: int) -> str:
    return "INF" if x >= INF else str(x)


def format_matrix(names: List[str], D: Matrix) -> List[str]:
    lines = ["     " + "".join(f"{v:>5}" for v in names)]
    for i, a in enumerate(names):
        lines.append(f"{a:<5}" + "".join(f"{fmt(x):>5}" for x in D[i]))
    return lines


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "travel_minutes.csv")
    W = g.weight_matrix()
    n = len(g.names)
    s1, s2 = Stats(), Stats()
    slow = slow_apsp(W, s1)
    fast = faster_apsp(W, s2)
    print("Shortest peak-hour travel minutes (row = from, column = to):")
    for line in format_matrix(g.names, fast):
        print(line)
    print(f"SLOW-APSP: {s1.products} products, {s1.steps} min-plus steps")
    print(f"FASTER-APSP: {s2.products} products, {s2.steps} min-plus steps")
    print("Both methods agree:", "yes" if slow == fast else "no")
    i, j = max(((i, j) for i in range(n) for j in range(n)), key=lambda p: (fast[p[0]][p[1]], -p[0], -p[1]))
    print(f"Longest shortest trip: {g.names[i]} -> {g.names[j]} {fmt(fast[i][j])} min")


if __name__ == "__main__":
    main()
