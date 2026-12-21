"""Divide-and-conquer matrix multiplication with index calculation
(CLRS 4th ed., Section 4.1, MATRIX-MULTIPLY-RECURSIVE) applied to a real problem:
a central kitchen working out the ingredients each outlet needs tomorrow.

MATRIX-MULTIPLY-RECURSIVE(A, B, C, n) computes C = C + A*B for n x n matrices, n a power of 2.
Base case n = 1: c11 = c11 + a11 * b11. Otherwise partition A, B and C into four n/2 x n/2
quadrants by *index calculation* (just row/column offsets into the same arrays, no copying,
Θ(1) per partition) and make 8 recursive calls:
    C11 += A11*B11, C11 += A12*B21, C12 += A11*B12, C12 += A12*B22,
    C21 += A21*B11, C21 += A22*B21, C22 += A21*B12, C22 += A22*B22.
Recurrence T(n) = 8T(n/2) + Θ(1)  =>  Θ(n³).

Problem: orders[o][d] = portions of dish d ordered by outlet o; recipe[d][g] = units of
ingredient g per portion. (orders x recipe)[o][g] = units of ingredient g outlet o needs.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Matrix = List[List[int]]

# The 8 recursive calls, as (C quadrant, A quadrant, B quadrant); quadrant = (row half, col half).
CALLS = [((0, 0), (0, 0), (0, 0)), ((0, 0), (0, 1), (1, 0)),
         ((0, 1), (0, 0), (0, 1)), ((0, 1), (0, 1), (1, 1)),
         ((1, 0), (1, 0), (0, 0)), ((1, 0), (1, 1), (1, 0)),
         ((1, 1), (1, 0), (0, 1)), ((1, 1), (1, 1), (1, 1))]


@dataclass
class Stats:
    multiplications: int = 0
    calls: int = 0
    max_depth: int = 0


def matrix_multiply_recursive(A: Matrix, B: Matrix, C: Matrix, n: int,
                              ar: int = 0, ac: int = 0, br: int = 0, bc: int = 0, cr: int = 0, cc: int = 0,
                              stats: Optional[Stats] = None, on_step: Optional[Callable] = None,
                              depth: int = 0) -> None:
    """C[cr.., cc..] += A[ar.., ac..] * B[br.., bc..] on n x n sub-matrices given by their top-left offsets.

    on_step("call", depth, n, (ar, ac), (br, bc), (cr, cc)) on entry;
    on_step("mult", i, j, k, new_c) in the base case (absolute indices).
    """
    if stats:
        stats.calls += 1
        stats.max_depth = max(stats.max_depth, depth)
    if on_step:
        on_step("call", depth, n, (ar, ac), (br, bc), (cr, cc))
    if n == 1:                                            # CLRS: base case, c11 = c11 + a11 * b11
        C[cr][cc] += A[ar][ac] * B[br][bc]
        if stats:
            stats.multiplications += 1
        if on_step:
            on_step("mult", cr, cc, ac, C[cr][cc])
        return
    h = n // 2                                            # CLRS: partition by index calculation
    for (ci, cj), (ai, aj), (bi, bj) in CALLS:            # the 8 recursive calls
        matrix_multiply_recursive(A, B, C, h,
                                  ar + ai * h, ac + aj * h, br + bi * h, bc + bj * h, cr + ci * h, cc + cj * h,
                                  stats, on_step, depth + 1)


def multiply(A: Matrix, B: Matrix, stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> Matrix:
    """A x B for square matrices of any size: pad with zeros to the next power of 2, recurse, trim."""
    n = len(A)
    if n == 0:
        return []
    if len(B) != n or any(len(r) != n for r in A) or any(len(r) != n for r in B):
        raise ValueError("A and B must be square matrices of the same size")
    m = 1
    while m < n:
        m *= 2
    P = [r + [0] * (m - n) for r in A] + [[0] * m for _ in range(m - n)]
    Q = [r + [0] * (m - n) for r in B] + [[0] * m for _ in range(m - n)]
    C = [[0] * m for _ in range(m)]
    matrix_multiply_recursive(P, Q, C, m, stats=stats, on_step=on_step)
    return [row[:n] for row in C[:n]]


def load_matrix(path: Path) -> Tuple[List[str], List[str], Matrix]:
    """CSV with a header row of column names and a first column of row names."""
    with open(path, newline="") as f:
        rows = [r for r in csv.reader(f) if r]
    return [r[0] for r in rows[1:]], rows[0][1:], [[int(x) for x in r[1:]] for r in rows[1:]]


def main() -> None:
    data = Path(__file__).resolve().parents[1] / "data"
    outlets, _, orders = load_matrix(data / "orders.csv")
    _, ingredients, recipe = load_matrix(data / "recipes.csv")
    st = Stats()
    need = multiply(orders, recipe, st)
    print("Ingredients per outlet:", ", ".join(ingredients))
    for o, row in zip(outlets, need):
        print(f"  {o + ':':<6}" + "".join(f" {v:4d}" for v in row))
    print("Kitchen total:", " ".join(f"{sum(c):4d}" for c in zip(*need)))
    print(f"Scalar multiplications: {st.multiplications}  Recursive calls: {st.calls}  Depth: {st.max_depth}")


if __name__ == "__main__":
    main()
