"""Standard matrix multiplication (CLRS 4th ed., Section 4.1) applied to a real problem:
stress-testing 4 investment funds under 4 market scenarios.

MATRIX-MULTIPLY(A, B, C, n): three nested loops; c[i][j] accumulates a[i][k] * b[k][j]
over k. CLRS computes C = C + A*B; here C starts at zero, so C = A*B. The same loops
work for rectangular p x q times q x r matrices: p*q*r scalar multiplications.

Problem: H[f][a] = RM million fund f holds in asset class a; S[a][s] = profit or loss in
RM thousand per RM 1 million of asset a under scenario s. Then (H x S)[f][s] is fund f's
profit or loss (RM thousand) in scenario s.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Matrix = List[List[int]]


@dataclass
class Stats:
    multiplications: int = 0
    additions: int = 0


def matrix_multiply(A: Matrix, B: Matrix, stats: Optional[Stats] = None,
                    on_step: Optional[Callable] = None) -> Matrix:
    """Return A x B. on_step("mult", i, j, k, partial) after each product, on_step("cell", i, j, value)."""
    p, q = len(A), len(B)
    if any(len(row) != q for row in A):
        raise ValueError("columns of A must equal rows of B")
    r = len(B[0]) if q else 0
    C = [[0] * r for _ in range(p)]
    for i in range(p):                         # CLRS: for i = 1 to n
        for j in range(r):                     # CLRS: for j = 1 to n
            for k in range(q):                 # CLRS: for k = 1 to n
                C[i][j] += A[i][k] * B[k][j]   # c_ij = c_ij + a_ik * b_kj
                if stats:
                    stats.multiplications += 1
                    stats.additions += 1
                if on_step:
                    on_step("mult", i, j, k, C[i][j])
            if on_step:
                on_step("cell", i, j, C[i][j])
    return C


def load_matrix(path: Path) -> Tuple[List[str], List[str], Matrix]:
    """CSV with a header row of column names and a first column of row names."""
    with open(path, newline="") as f:
        rows = [r for r in csv.reader(f) if r]
    cols = rows[0][1:]
    return [r[0] for r in rows[1:]], cols, [[int(x) for x in r[1:]] for r in rows[1:]]


def main() -> None:
    data = Path(__file__).resolve().parents[1] / "data"
    funds, assets, H = load_matrix(data / "holdings.csv")
    _, scen, S = load_matrix(data / "shocks.csv")
    st = Stats()
    E = matrix_multiply(H, S, st)
    print("Fund P&L by scenario (RM thousand):", ", ".join(scen))
    for f, row in zip(funds, E):
        print(f"  {f}: " + " ".join(f"{v:6d}" for v in row))
    worst = min((v, f, s) for f, row in zip(funds, E) for s, v in zip(scen, row))
    print(f"Worst case: {worst[1]} under {worst[2]} = {worst[0]} thousand")
    print(f"Scalar multiplications: {st.multiplications}  Additions: {st.additions}")


if __name__ == "__main__":
    main()
