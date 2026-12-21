"""APPROX-TSP-TOUR (CLRS 4th ed., Section 35.2.1) applied to a real problem: a pharmacy
wholesaler's van leaves its depot, visits every clinic and pharmacy on today's list once,
and comes back, and we want a short round trip.

The road costs here are straight-line distances, so they obey the triangle inequality
(a metric TSP instance). APPROX-TSP-TOUR(G, c): pick a root r; T = MST-PRIM(G, c, r);
H = the vertices of T in the order of a preorder tree walk; return the cycle H (back to r).

Why it is a 2-approximation (Theorem 35.2): deleting one edge of the optimal tour H* gives
a spanning tree, so c(T) <= c(H*). A full walk W of T crosses every tree edge twice, so
c(W) = 2 c(T). Skipping already-visited vertices never adds cost under the triangle
inequality, so c(H) <= c(W) <= 2 c(H*).

Determinism (shared with Java): MST-PRIM uses the O(V^2) array version and breaks key ties
by the smaller vertex index; the preorder walk visits children in increasing vertex index.
Distances use sqrt(dx*dx + dy*dy) (correctly rounded in both languages).
The exact optimum is found by brute force over all (n-1)! orders.
"""
from __future__ import annotations

import csv
import itertools
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

Point = Tuple[float, float]


def dist(a: Point, b: Point) -> float:
    dx, dy = a[0] - b[0], a[1] - b[1]
    return math.sqrt(dx * dx + dy * dy)


def mst_prim(c: Sequence[Sequence[float]], r: int, on_step: Optional[Callable] = None) -> List[Optional[int]]:
    """CLRS MST-PRIM on a complete graph (array version, O(V^2)). Returns pi[] (parent of each vertex)."""
    n = len(c)
    key = [math.inf] * n
    pi: List[Optional[int]] = [None] * n
    in_q = [True] * n
    key[r] = 0.0                                          # CLRS: r.key = 0
    for _ in range(n):
        u = min((v for v in range(n) if in_q[v]), key=lambda v: (key[v], v))   # CLRS: u = EXTRACT-MIN(Q)
        in_q[u] = False
        if on_step:
            on_step("mst", u, pi[u])
        for v in range(n):
            if in_q[v] and c[u][v] < key[v]:              # CLRS: if v in Q and w(u, v) < v.key
                pi[v] = u
                key[v] = c[u][v]
    return pi


def preorder(pi: Sequence[Optional[int]], r: int) -> List[int]:
    """Preorder walk of the tree given by parent pointers; children in increasing index order."""
    children: List[List[int]] = [[] for _ in pi]
    for v, p in enumerate(pi):
        if p is not None:
            children[p].append(v)
    out: List[int] = []

    def walk(u: int) -> None:
        out.append(u)
        for v in children[u]:
            walk(v)
    walk(r)
    return out


def tour_cost(c: Sequence[Sequence[float]], tour: Sequence[int]) -> float:
    return sum(c[tour[i]][tour[(i + 1) % len(tour)]] for i in range(len(tour))) if len(tour) > 1 else 0.0


def approx_tsp_tour(c: Sequence[Sequence[float]], r: int = 0,
                    on_step: Optional[Callable] = None) -> Tuple[List[int], List[Optional[int]]]:
    """CLRS APPROX-TSP-TOUR: returns (tour H as a vertex list starting at r, MST parent array)."""
    pi = mst_prim(c, r, on_step)                         # CLRS: compute an MST T from root r
    H = preorder(pi, r)                                   # CLRS: H = preorder walk of T
    if on_step:
        on_step("tour", H, pi)
    return H, pi


def optimal_tour(c: Sequence[Sequence[float]], r: int = 0) -> Tuple[List[int], float]:
    """Exact TSP by trying every order of the other n - 1 vertices (first best order kept)."""
    n = len(c)
    rest = [v for v in range(n) if v != r]
    best, best_cost = [r] + rest, math.inf
    for perm in itertools.permutations(rest):
        t = [r, *perm]
        cost = tour_cost(c, t)
        if cost < best_cost - 1e-9:
            best, best_cost = t, cost
    return best, (best_cost if n > 1 else 0.0)


def mst_cost(c: Sequence[Sequence[float]], pi: Sequence[Optional[int]]) -> float:
    return sum(c[v][p] for v, p in enumerate(pi) if p is not None)


@dataclass
class Stops:
    codes: List[str]
    names: List[str]
    pts: List[Point]

    def matrix(self) -> List[List[float]]:
        return [[dist(a, b) for b in self.pts] for a in self.pts]


def load(path: Path) -> Stops:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    return Stops([r["stop"] for r in rows], [r["name"] for r in rows],
                 [(float(r["x_km"]), float(r["y_km"])) for r in rows])


def main() -> None:
    st = load(Path(__file__).resolve().parents[1] / "data" / "delivery_stops.csv")
    c = st.matrix()
    H, pi = approx_tsp_tour(c, 0)
    opt, opt_cost = optimal_tour(c, 0)
    h = tour_cost(c, H)
    print("MST edges:", ", ".join(f"{st.codes[p]}-{st.codes[v]}" for v, p in enumerate(pi) if p is not None),
          f"(cost {mst_cost(c, pi):.1f} km)")
    print("Approx tour:", " -> ".join(st.codes[v] for v in H + [H[0]]), f"= {h:.1f} km")
    print("Optimal tour:", " -> ".join(st.codes[v] for v in opt + [opt[0]]), f"= {opt_cost:.1f} km")
    print(f"Ratio: {h:.1f}/{opt_cost:.1f} = {h / opt_cost:.3f} (guarantee <= 2)")


if __name__ == "__main__":
    main()
