"""Least-squares approximation (CLRS 4th ed., Section 28.3) applied to a real problem:
fitting a smooth yield curve through Malaysian Government Securities (MGS) yields at 6 maturities.

Model: y(t) = c0 + c1 t + c2 t^2 (basis functions f_j(t) = t^j). With the m x n design matrix
A[i][j] = f_j(t_i), the coefficients that minimise ||A c - y||^2 satisfy the normal equations

    (A^T A) c = A^T y,

i.e. c = A^+ y with the pseudoinverse A^+ = (A^T A)^{-1} A^T. A^T A is symmetric positive definite when
the columns of A are independent, so the system is solved with LUP-DECOMPOSITION and LUP-SOLVE.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Matrix = List[List[float]]


def lup_decomposition(A: Matrix) -> List[int]:
    """CLRS LUP-DECOMPOSITION, in place. Returns pi."""
    n = len(A)
    pi = list(range(n))
    for k in range(n):
        p, kk = 0.0, k
        for i in range(k, n):
            if abs(A[i][k]) > p:
                p, kk = abs(A[i][k]), i
        if p == 0:
            raise ValueError("singular normal equations: basis columns are dependent")
        pi[k], pi[kk] = pi[kk], pi[k]
        A[k], A[kk] = A[kk], A[k]
        for i in range(k + 1, n):
            A[i][k] = A[i][k] / A[k][k]
            for j in range(k + 1, n):
                A[i][j] = A[i][j] - A[i][k] * A[k][j]
    return pi


def lup_solve(LU: Matrix, pi: List[int], b: List[float]) -> List[float]:
    """CLRS LUP-SOLVE on the packed factorisation."""
    n = len(LU)
    y = [0.0] * n
    for i in range(n):
        s = b[pi[i]]
        for j in range(i):
            s -= LU[i][j] * y[j]
        y[i] = s
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = y[i]
        for j in range(i + 1, n):
            s -= LU[i][j] * x[j]
        x[i] = s / LU[i][i]
    return x


def design_matrix(ts: List[float], degree: int) -> Matrix:
    """A[i][j] = t_i^j for j = 0..degree (polynomial basis, as in CLRS's example)."""
    A = []
    for t in ts:
        row, p = [], 1.0
        for _ in range(degree + 1):
            row.append(p)
            p *= t
        A.append(row)
    return A


def normal_equations(A: Matrix, y: List[float]) -> Tuple[Matrix, List[float]]:
    """A^T A and A^T y, summed over the data points in order."""
    m, n = len(A), len(A[0])
    AtA = [[0.0] * n for _ in range(n)]
    Aty = [0.0] * n
    for j in range(n):
        for k in range(n):
            s = 0.0
            for i in range(m):
                s += A[i][j] * A[i][k]
            AtA[j][k] = s
        s = 0.0
        for i in range(m):
            s += A[i][j] * y[i]
        Aty[j] = s
    return AtA, Aty


def least_squares(ts: List[float], ys: List[float], degree: int,
                  on_step: Optional[Callable] = None) -> List[float]:
    """Coefficients c (lowest degree first) of the least-squares polynomial of the given degree.
    on_step(event, info): "design" {A}, "normal" {AtA, Aty}, "solved" {c}."""
    if len(ts) < degree + 1:
        raise ValueError("need at least degree + 1 points")
    A = design_matrix(ts, degree)
    if on_step:
        on_step("design", {"A": A})
    AtA, Aty = normal_equations(A, ys)
    if on_step:
        on_step("normal", {"AtA": [r[:] for r in AtA], "Aty": Aty[:]})
    LU = [r[:] for r in AtA]
    pi = lup_decomposition(LU)
    c = lup_solve(LU, pi, Aty)
    if on_step:
        on_step("solved", {"c": c})
    return c


def evaluate(c: List[float], t: float) -> float:
    """Horner's rule."""
    v = 0.0
    for coef in reversed(c):
        v = v * t + coef
    return v


def sse(c: List[float], ts: List[float], ys: List[float]) -> float:
    s = 0.0
    for t, y in zip(ts, ys):
        r = y - evaluate(c, t)
        s += r * r
    return s


def load(path: Path) -> Tuple[List[float], List[float]]:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    return [float(r["maturity_years"]) for r in rows], [float(r["yield_pct"]) for r in rows]


def fmt(v: float, d: int = 6) -> str:
    s = f"{v:.{d}f}"
    return "0." + "0" * d if s == "-0." + "0" * d else s


def main() -> None:
    ts, ys = load(Path(__file__).resolve().parents[1] / "data" / "mgs_yields.csv")
    line = least_squares(ts, ys, 1)
    quad = least_squares(ts, ys, 2)
    print("line: c0 " + fmt(line[0]) + "  c1 " + fmt(line[1]) + "  SSE " + fmt(sse(line, ts, ys)))
    print("quadratic: c0 " + fmt(quad[0]) + "  c1 " + fmt(quad[1]) + "  c2 " + fmt(quad[2])
          + "  SSE " + fmt(sse(quad, ts, ys)))
    print("fitted: " + ", ".join(f"{int(t)}y {fmt(evaluate(quad, t), 3)}" for t in ts))
    print("interpolated: 4y " + fmt(evaluate(quad, 4.0), 3) + "%  8y " + fmt(evaluate(quad, 8.0), 3) + "%")


if __name__ == "__main__":
    main()
