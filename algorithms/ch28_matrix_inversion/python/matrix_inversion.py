"""Matrix inversion via LUP decomposition (CLRS 4th ed., Section 28.2) applied to a real problem:
inverting a covariance matrix to find the minimum-variance portfolio of 4 Malaysian asset classes.

CLRS 28.2: factor P A = L U once with LUP-DECOMPOSITION (Theta(n^3)), then for each column j solve
A x_j = e_j with LUP-SOLVE (Theta(n^2) each). The solutions x_1..x_n are the columns of A^{-1}, so the
whole inverse costs Theta(n^3), the same as matrix multiplication.

The minimum-variance portfolio (fully invested, shorting allowed) is w = S^{-1} 1 / (1^T S^{-1} 1), with
variance 1 / (1^T S^{-1} 1).
"""
from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Matrix = List[List[float]]


class SingularMatrixError(ValueError):
    pass


def lup_decomposition(A: Matrix) -> List[int]:
    """CLRS LUP-DECOMPOSITION, in place (L below the diagonal, U on and above). Returns pi."""
    n = len(A)
    pi = list(range(n))
    for k in range(n):
        p, kk = 0.0, k
        for i in range(k, n):                       # partial pivoting: largest |a_ik|
            if abs(A[i][k]) > p:
                p, kk = abs(A[i][k]), i
        if p == 0:
            raise SingularMatrixError("singular matrix: no inverse")
        pi[k], pi[kk] = pi[kk], pi[k]
        A[k], A[kk] = A[kk], A[k]
        for i in range(k + 1, n):
            A[i][k] = A[i][k] / A[k][k]
            for j in range(k + 1, n):
                A[i][j] = A[i][j] - A[i][k] * A[k][j]
    return pi


def lup_solve(LU: Matrix, pi: List[int], b: List[float]) -> List[float]:
    """CLRS LUP-SOLVE on the packed in-place factorisation: L y = P b, then U x = y."""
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


def invert(A: Matrix, on_step: Optional[Callable] = None) -> Matrix:
    """A^{-1} by LUP: factor once, then solve A x = e_j for every column j.
    on_step(event, info): "factor" {LU, pi}, then "column" {j, x} for each column of the inverse."""
    n = len(A)
    LU = [row[:] for row in A]
    pi = lup_decomposition(LU)                      # Theta(n^3), once
    if on_step:
        on_step("factor", {"LU": LU, "pi": pi})
    inv = [[0.0] * n for _ in range(n)]
    for j in range(n):                              # n solves of Theta(n^2) each
        e = [1.0 if i == j else 0.0 for i in range(n)]
        x = lup_solve(LU, pi, e)
        for i in range(n):
            inv[i][j] = x[i]
        if on_step:
            on_step("column", {"j": j, "x": x})
    return inv


def matmul(A: Matrix, B: Matrix) -> Matrix:
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def min_variance_weights(S_inv: Matrix) -> Tuple[List[float], float]:
    """w = S^{-1} 1 / (1^T S^{-1} 1) and the portfolio volatility sqrt(1 / (1^T S^{-1} 1))."""
    row_sums = []
    for row in S_inv:
        t = 0.0
        for v in row:
            t += v
        row_sums.append(t)
    total = 0.0
    for v in row_sums:
        total += v
    return [v / total for v in row_sums], math.sqrt(1.0 / total)


def load(path: Path) -> Tuple[List[str], Matrix]:
    with open(path, newline="") as f:
        rows = [r for r in csv.reader(f) if r]
    return rows[0][1:], [[float(v) for v in r[1:]] for r in rows[1:]]


def fmt(v: float, d: int = 4) -> str:
    s = f"{v:.{d}f}"
    return "0." + "0" * d if s == "-0." + "0" * d else s


def main() -> None:
    names, S = load(Path(__file__).resolve().parents[1] / "data" / "covariance.csv")
    S_inv = invert(S)
    for name, row in zip(names, S_inv):
        print(f"inverse {name}: " + " ".join(fmt(v) for v in row))
    w, vol = min_variance_weights(S_inv)
    print("min-variance weights: " + ", ".join(f"{nm} {fmt(100 * v, 2)}%" for nm, v in zip(names, w)))
    print(f"portfolio volatility: {fmt(100 * vol, 2)}% a year")


if __name__ == "__main__":
    main()
