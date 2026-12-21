"""LU and LUP decomposition with LUP-SOLVE (CLRS 4th ed., Section 28.1) applied to a real problem:
replicating a structured note. A bank sells notes whose one-year payoff depends on 4 market scenarios.
Row s of A holds what one unit of each traded asset (equity fund, government bond, gold, a put option)
pays in scenario s, and b holds the note's payoff. The holdings x with A x = b replicate the note exactly,
so the note's no-arbitrage price is the cost of x at today's asset prices.

LU-DECOMPOSITION(A, n): Gaussian elimination without pivoting, A = L U.
LUP-DECOMPOSITION(A, n): in place, with partial pivoting (largest |a_ik| in column k), P A = L U.
LUP-SOLVE(L, U, pi, b, n): forward substitution L y = P b, then back substitution U x = y.
Once A is factored, every new right-hand side b costs only Theta(n^2).
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Matrix = List[List[float]]


class SingularMatrixError(ValueError):
    pass


def lu_decomposition(A: Matrix) -> Tuple[Matrix, Matrix]:
    """CLRS LU-DECOMPOSITION: returns (L, U) with A = L U; no pivoting, fails on a zero pivot."""
    n = len(A)
    a = [row[:] for row in A]                       # the procedure overwrites A; work on a copy
    L = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    U = [[0.0] * n for _ in range(n)]
    for k in range(n):                              # CLRS: for k = 1 to n
        if a[k][k] == 0:
            raise SingularMatrixError("zero pivot: use LUP-DECOMPOSITION")
        U[k][k] = a[k][k]
        for i in range(k + 1, n):
            L[i][k] = a[i][k] / a[k][k]             # l_ik = a_ik / u_kk  (column of multipliers)
            U[k][i] = a[k][i]                       # u_ki = a_ki         (row of U)
        for i in range(k + 1, n):                   # Schur complement
            for j in range(k + 1, n):
                a[i][j] = a[i][j] - L[i][k] * U[k][j]
    return L, U


def lup_decomposition(A: Matrix, on_step: Optional[Callable] = None) -> List[int]:
    """CLRS LUP-DECOMPOSITION, in place: afterwards A holds L (below the diagonal, unit diagonal implied)
    and U (on and above it); returns pi, where row i of P A is row pi[i] of the original A.
    on_step(event, info) is an optional hook: "pivot", "swap", "eliminate", "column"."""
    n = len(A)
    pi = list(range(n))                             # CLRS: pi[i] = i
    for k in range(n):
        p, kk = 0.0, k
        for i in range(k, n):                       # find the largest |a_ik| on or below the diagonal
            if abs(A[i][k]) > p:
                p, kk = abs(A[i][k]), i
        if p == 0:
            raise SingularMatrixError("singular matrix")
        if on_step:
            on_step("pivot", {"k": k, "row": kk, "A": A, "pi": pi})
        pi[k], pi[kk] = pi[kk], pi[k]               # exchange pi[k] with pi[k']
        A[k], A[kk] = A[kk], A[k]                   # exchange rows k and k' of A
        if on_step and kk != k:
            on_step("swap", {"k": k, "row": kk, "A": A, "pi": pi})
        for i in range(k + 1, n):
            A[i][k] = A[i][k] / A[k][k]             # multiplier l_ik, stored where the zero would be
            for j in range(k + 1, n):
                A[i][j] = A[i][j] - A[i][k] * A[k][j]   # update the Schur complement
            if on_step:
                on_step("eliminate", {"k": k, "i": i, "A": A, "pi": pi})
        if on_step:
            on_step("column", {"k": k, "A": A, "pi": pi})
    return pi


def split_lu(A: Matrix) -> Tuple[Matrix, Matrix]:
    """Split an in-place LUP result into explicit L (unit lower) and U (upper)."""
    n = len(A)
    L = [[1.0 if i == j else (A[i][j] if j < i else 0.0) for j in range(n)] for i in range(n)]
    U = [[A[i][j] if j >= i else 0.0 for j in range(n)] for i in range(n)]
    return L, U


def lup_solve(L: Matrix, U: Matrix, pi: List[int], b: List[float],
              on_step: Optional[Callable] = None) -> List[float]:
    """CLRS LUP-SOLVE: solve L U x = P b. Theta(n^2). on_step("forward"|"back", i, value)."""
    n = len(L)
    y = [0.0] * n
    for i in range(n):                              # forward substitution: L y = P b
        s = b[pi[i]]
        for j in range(i):
            s -= L[i][j] * y[j]
        y[i] = s
        if on_step:
            on_step("forward", i, y[i])
    x = [0.0] * n
    for i in range(n - 1, -1, -1):                  # back substitution: U x = y
        s = y[i]
        for j in range(i + 1, n):
            s -= U[i][j] * x[j]
        x[i] = s / U[i][i]
        if on_step:
            on_step("back", i, x[i])
    return x


def solve(A: Matrix, b: List[float]) -> List[float]:
    """Convenience: factor a copy of A with LUP-DECOMPOSITION and solve A x = b."""
    a = [row[:] for row in A]
    pi = lup_decomposition(a)
    L, U = split_lu(a)
    return lup_solve(L, U, pi, b)


def load(path: Path):
    """Returns (scenarios, assets, A, notes {name: payoff b}, prices of the assets)."""
    with open(path, newline="") as f:
        rows = [r for r in csv.reader(f) if r]
    head = rows[0]
    assets = [h for h in head[1:] if not h.startswith("NOTE")]
    na = len(assets)
    body = [r for r in rows[1:] if r[0] != "price"]
    price_row = next(r for r in rows[1:] if r[0] == "price")
    scenarios = [r[0] for r in body]
    A = [[float(v) for v in r[1:1 + na]] for r in body]
    notes = {head[c]: [float(r[c]) for r in body] for c in range(1 + na, len(head))}
    prices = [float(v) for v in price_row[1:1 + na]]
    return scenarios, assets, A, notes, prices


def fmt(v: float, d: int = 4) -> str:
    s = f"{v:.{d}f}"
    return "0." + "0" * d if s == "-0." + "0" * d else s


def main() -> None:
    scenarios, assets, A, notes, prices = load(Path(__file__).resolve().parents[1] / "data" / "note_payoffs.csv")
    a = [row[:] for row in A]
    pi = lup_decomposition(a)                       # factor once ...
    L, U = split_lu(a)
    print("pi:", " ".join(str(p) for p in pi), "  pivot rows:", ", ".join(scenarios[p] for p in pi))
    print("U diagonal:", " ".join(fmt(U[i][i]) for i in range(len(U))))
    for name, b in notes.items():                   # ... then solve each note in Theta(n^2)
        x = lup_solve(L, U, pi, b)
        price = 0.0
        for p, v in zip(prices, x):
            price += p * v
        print(f"{name}: " + ", ".join(f"{asset} {fmt(v)}" for asset, v in zip(assets, x)) + f"  price RM {fmt(price)}")


if __name__ == "__main__":
    main()
