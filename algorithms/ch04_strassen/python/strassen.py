"""Strassen's algorithm (CLRS 4th ed., Section 4.2) applied to a real problem:
counting two-leg flight itineraries from Malaysian airports to long-haul destinations.

STRASSEN for n x n matrices (n a power of 2):
  1. Partition A, B, C into n/2 x n/2 quadrants.
  2. Form 10 sums/differences S1..S10 (Θ(n²) scalar additions):
       S1 = B12 - B22   S2 = A11 + A12   S3 = A21 + A22   S4 = B21 - B11   S5 = A11 + A22
       S6 = B11 + B22   S7 = A12 - A22   S8 = B21 + B22   S9 = A11 - A21   S10 = B11 + B12
  3. Recursively compute 7 products:
       P1 = A11·S1  P2 = S2·B22  P3 = S3·B11  P4 = A22·S4  P5 = S5·S6  P6 = S7·S8  P7 = S9·S10
  4. Combine:  C11 = P5 + P4 - P2 + P6   C12 = P1 + P2
               C21 = P3 + P4             C22 = P5 + P1 - P3 - P7
T(n) = 7T(n/2) + Θ(n²) = Θ(n^lg 7) ≈ Θ(n^2.81).  (CLRS adds the result into C, i.e. C = C + A·B;
here C starts at zero.) Sizes that are not powers of 2 are padded with zeros.

Problem: A[o][h] = daily flights from origin o to hub h; B[h][d] = daily flights from hub h to
destination d. (A x B)[o][d] = number of distinct two-leg itineraries from o to d per day.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Matrix = List[List[int]]

S_DEF = ["B12 − B22", "A11 + A12", "A21 + A22", "B21 − B11", "A11 + A22",
         "B11 + B22", "A12 − A22", "B21 + B22", "A11 − A21", "B11 + B12"]
P_DEF = ["A11·S1", "S2·B22", "S3·B11", "A22·S4", "S5·S6", "S7·S8", "S9·S10"]
C_DEF = ["P5 + P4 − P2 + P6", "P1 + P2", "P3 + P4", "P5 + P1 − P3 − P7"]


@dataclass
class Stats:
    multiplications: int = 0
    additions: int = 0          # scalar additions and subtractions
    calls: int = 0


def _add(X: Matrix, Y: Matrix, st: Stats, sign: int = 1) -> Matrix:
    st.additions += len(X) * len(X)
    return [[x + sign * y for x, y in zip(rx, ry)] for rx, ry in zip(X, Y)]


def _quad(M: Matrix, i: int, j: int) -> Matrix:
    h = len(M) // 2
    return [row[j * h:(j + 1) * h] for row in M[i * h:(i + 1) * h]]


def strassen_square(A: Matrix, B: Matrix, st: Stats, on_step: Optional[Callable] = None, depth: int = 0) -> Matrix:
    """A x B for n x n matrices, n a power of 2. on_step("sums", depth, S), ("product", depth, k, P),
    ("combine", depth, C) report the steps of each call."""
    st.calls += 1
    n = len(A)
    if n == 1:                                            # base case: one scalar multiplication
        st.multiplications += 1
        return [[A[0][0] * B[0][0]]]
    A11, A12, A21, A22 = _quad(A, 0, 0), _quad(A, 0, 1), _quad(A, 1, 0), _quad(A, 1, 1)   # step 1
    B11, B12, B21, B22 = _quad(B, 0, 0), _quad(B, 0, 1), _quad(B, 1, 0), _quad(B, 1, 1)
    S = [_add(B12, B22, st, -1), _add(A11, A12, st), _add(A21, A22, st), _add(B21, B11, st, -1),   # step 2
         _add(A11, A22, st), _add(B11, B22, st), _add(A12, A22, st, -1), _add(B21, B22, st),
         _add(A11, A21, st, -1), _add(B11, B12, st)]
    if on_step:
        on_step("sums", depth, S)
    pairs = [(A11, S[0]), (S[1], B22), (S[2], B11), (A22, S[3]), (S[4], S[5]), (S[6], S[7]), (S[8], S[9])]
    P = []
    for k, (X, Y) in enumerate(pairs):                    # step 3: 7 recursive products
        P.append(strassen_square(X, Y, st, on_step, depth + 1))
        if on_step:
            on_step("product", depth, k, P[-1])
    P1, P2, P3, P4, P5, P6, P7 = P
    C11 = _add(_add(_add(P5, P4, st), P2, st, -1), P6, st)                                 # step 4
    C12 = _add(P1, P2, st)
    C21 = _add(P3, P4, st)
    C22 = _add(_add(_add(P5, P1, st), P3, st, -1), P7, st, -1)
    C = [r1 + r2 for r1, r2 in zip(C11, C12)] + [r1 + r2 for r1, r2 in zip(C21, C22)]
    if on_step:
        on_step("combine", depth, C)
    return C


def strassen(A: Matrix, B: Matrix, stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> Matrix:
    """A x B for square matrices of any size (zero-padded to a power of 2)."""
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
    C = strassen_square(P, Q, stats if stats is not None else Stats(), on_step)
    return [row[:n] for row in C[:n]]


def load_matrix(path: Path) -> Tuple[List[str], List[str], Matrix]:
    """CSV with a header row of column names and a first column of row names."""
    with open(path, newline="") as f:
        rows = [r for r in csv.reader(f) if r]
    return [r[0] for r in rows[1:]], rows[0][1:], [[int(x) for x in r[1:]] for r in rows[1:]]


def main() -> None:
    data = Path(__file__).resolve().parents[1] / "data"
    origins, _, A = load_matrix(data / "origin_to_hub.csv")
    _, dests, B = load_matrix(data / "hub_to_dest.csv")
    st = Stats()
    C = strassen(A, B, st)
    print("Two-leg itineraries per day:", ", ".join(dests))
    for o, row in zip(origins, C):
        print(f"  {o}:" + "".join(f" {v:3d}" for v in row))
    best = max((v, o, d) for o, row in zip(origins, C) for d, v in zip(dests, row))
    print(f"Best connected: {best[1]} -> {best[2]} with {best[0]} itineraries")
    n = len(A)
    print(f"Strassen: {st.multiplications} multiplications, {st.additions} additions, {st.calls} calls")
    print(f"Standard: {n ** 3} multiplications, {n * n * (n - 1)} additions")


if __name__ == "__main__":
    main()
