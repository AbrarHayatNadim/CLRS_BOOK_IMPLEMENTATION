"""APPROX-MIN-WEIGHT-VC (CLRS 4th ed., Section 35.4) applied to a real problem: a water utility
must monitor every pipeline segment of a district network. A monitoring station at a junction
watches every segment that meets there, and stations cost different amounts at different
junctions. Find a cheap set of junctions covering every segment (minimum-weight vertex cover).

APPROX-MIN-WEIGHT-VC(G, w): solve the linear-programming relaxation
    minimise sum w(v) x(v)  subject to  x(u) + x(v) >= 1 for every edge (u, v),  0 <= x(v) <= 1,
giving x̄; return C = {v : x̄(v) >= 1/2}. Each edge has an endpoint with x̄ >= 1/2, so C is a
cover, and w(C) <= 2 z*_LP <= 2 w(C*) (Theorem 35.7).

Solving the LP exactly (no libraries): with positive weights the upper bounds x <= 1 never bind,
so we solve the dual "edge-pricing" LP in standard form,
    maximise sum y(e)  subject to  sum_{e touching v} y(e) <= w(v),  y >= 0,
with CLRS SIMPLEX (Chapter 29: slack form, PIVOT, Bland's smallest-index rule against cycling)
in exact rational arithmetic. Its basic solution with all y = 0 is feasible because w >= 0,
so no INITIALIZE-SIMPLEX phase is needed. The primal x̄ is read from the final objective row:
x̄(v) = -c(slack of v) if that slack is nonbasic, else 0 (CLRS equation 29.91). Strong duality
makes both optimal values equal. The exact optimum C* is found by brute force over all subsets.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

Edge = Tuple[int, int]


@dataclass
class LpResult:
    x: List[Fraction]                 # primal: fractional cover
    y: List[Fraction]                 # dual: edge prices
    value: Fraction                   # z*_LP (equal for both by strong duality)
    pivots: int = 0


def pivot(N: List[int], B: List[int], A: Dict[int, Dict[int, Fraction]], b: Dict[int, Fraction],
          c: Dict[int, Fraction], v: Fraction, l: int, e: int):
    """CLRS PIVOT(N, B, A, b, c, v, l, e): x_e enters the basis, x_l leaves."""
    nA: Dict[int, Dict[int, Fraction]] = {e: {}}
    nb: Dict[int, Fraction] = {}
    nb[e] = b[l] / A[l][e]                                   # new row for the entering variable
    for j in N:
        if j != e:
            nA[e][j] = A[l][j] / A[l][e]
    nA[e][l] = 1 / A[l][e]
    for i in B:                                              # the other constraints
        if i == l:
            continue
        nb[i] = b[i] - A[i][e] * nb[e]
        nA[i] = {}
        for j in N:
            if j != e:
                nA[i][j] = A[i][j] - A[i][e] * nA[e][j]
        nA[i][l] = -A[i][e] * nA[e][l]
    nv = v + c[e] * nb[e]                                    # objective function
    nc: Dict[int, Fraction] = {}
    for j in N:
        if j != e:
            nc[j] = c[j] - c[e] * nA[e][j]
    nc[l] = -c[e] * nA[e][l]
    nN = sorted([j for j in N if j != e] + [l])
    nB = sorted([i for i in B if i != l] + [e])
    return nN, nB, nA, nb, nc, nv


def simplex_max(Amat: Sequence[Sequence[int]], bvec: Sequence[int], cvec: Sequence[int],
                on_pivot: Optional[Callable] = None):
    """CLRS SIMPLEX for: maximise c.y s.t. A y <= b, y >= 0, with b >= 0 (initial basis feasible).
    Returns (y, final c over all variables, value, pivots). Bland's rule: smallest indices."""
    m, n = len(Amat), len(cvec)                              # m constraints, n variables
    N = list(range(n))
    B = list(range(n, n + m))
    A = {n + i: {j: Fraction(Amat[i][j]) for j in range(n)} for i in range(m)}
    b = {n + i: Fraction(bvec[i]) for i in range(m)}
    c = {j: Fraction(cvec[j]) for j in range(n)}
    v = Fraction(0)
    pivots = 0
    while True:
        enter = [j for j in N if c[j] > 0]                   # CLRS: some j in N with c_j > 0
        if not enter:
            break
        e = min(enter)
        best, l = None, None
        for i in B:                                          # minimum-ratio test
            if A[i][e] > 0:
                ratio = b[i] / A[i][e]
                if best is None or ratio < best or (ratio == best and i < l):
                    best, l = ratio, i
        if l is None:
            raise ValueError("unbounded")
        N, B, A, b, c, v = pivot(N, B, A, b, c, v, l, e)
        pivots += 1
        if on_pivot:
            on_pivot(e, l, [b[j] if j in B else Fraction(0) for j in range(n)], v)
    y = [b[j] if j in B else Fraction(0) for j in range(n)]
    full_c = {j: (c[j] if j in N else Fraction(0)) for j in range(n + m)}
    return y, full_c, v, pivots


def solve_vc_lp(n: int, edges: Sequence[Edge], w: Sequence[int], on_pivot: Optional[Callable] = None) -> LpResult:
    """Optimal fractional vertex cover x̄ and edge prices ȳ, both exact."""
    m = len(edges)
    if m == 0:
        return LpResult([Fraction(0)] * n, [], Fraction(0), 0)
    Amat = [[1 if v in e else 0 for e in edges] for v in range(n)]   # one row per vertex
    y, c, value, pivots = simplex_max(Amat, list(w), [1] * m, on_pivot)
    x = [-c[m + v] for v in range(n)]                        # CLRS (29.91): dual from slack coefficients
    return LpResult(x, y, value, pivots)


def approx_min_weight_vc(n: int, edges: Sequence[Edge], w: Sequence[int],
                         on_pivot: Optional[Callable] = None) -> Tuple[Set[int], LpResult]:
    """CLRS APPROX-MIN-WEIGHT-VC: C = {v : x̄(v) >= 1/2}."""
    lp = solve_vc_lp(n, edges, w, on_pivot)                  # CLRS: compute x̄, an optimal LP solution
    C = {v for v in range(n) if lp.x[v] >= Fraction(1, 2)}   # CLRS: if x̄(v) >= 1/2 then C = C U {v}
    return C, lp


def is_cover(edges: Sequence[Edge], C: Set[int]) -> bool:
    return all(u in C or v in C for u, v in edges)


def optimal_weighted_cover(n: int, edges: Sequence[Edge], w: Sequence[int]) -> Set[int]:
    """Exact minimum-weight vertex cover over all 2^n subsets; ties to the lowest bitmask."""
    best, best_w = None, None
    for mask in range(1 << n):
        if all(mask >> u & 1 or mask >> v & 1 for u, v in edges):
            cost = sum(w[i] for i in range(n) if mask >> i & 1)
            if best_w is None or cost < best_w:
                best, best_w = mask, cost
    return {i for i in range(n) if best >> i & 1}


@dataclass
class Network:
    names: List[str]
    weights: List[int]
    edges: List[Edge] = field(default_factory=list)


def load(junctions: Path, segments: Path) -> Network:
    with open(junctions, newline="") as f:
        rows = list(csv.DictReader(f))
    net = Network([r["junction"] for r in rows], [int(r["station_cost_k"]) for r in rows])
    with open(segments, newline="") as f:
        for r in csv.DictReader(f):
            net.edges.append((net.names.index(r["from"]), net.names.index(r["to"])))
    return net


def fmt(q: Fraction) -> str:
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def main() -> None:
    d = Path(__file__).resolve().parents[1] / "data"
    net = load(d / "junctions.csv", d / "pipe_segments.csv")
    n = len(net.names)
    C, lp = approx_min_weight_vc(n, net.edges, net.weights)
    opt = optimal_weighted_cover(n, net.edges, net.weights)
    wc = sum(net.weights[v] for v in C)
    wo = sum(net.weights[v] for v in opt)
    print("LP solution x:", " ".join(f"{net.names[v]}={fmt(lp.x[v])}" for v in range(n)),
          f"(z*_LP = {float(lp.value):g}, {lp.pivots} pivots)")
    print("Rounded cover (x >= 1/2):", " ".join(sorted(net.names[v] for v in C)), f"cost RM {wc}k")
    print("Optimum:", " ".join(sorted(net.names[v] for v in opt)), f"cost RM {wo}k")
    print(f"Ratio: {wc}/{wo} = {wc / wo:.3f} (guarantee <= 2; LP bound {wc}/{float(lp.value):g} = {float(wc / lp.value):.3f})")


if __name__ == "__main__":
    main()
