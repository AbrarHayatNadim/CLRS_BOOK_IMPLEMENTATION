"""Matrix-chain multiplication (CLRS 4th ed., Section 14.2) applied to a real problem:
choosing the cheapest order for a chain of six matrix products in a scoring pipeline.

MATRIX-CHAIN-ORDER(p, n)       m[i, j] = fewest scalar multiplications for A_i..A_j,
                               s[i, j] = the k where the best plan splits (A_i..A_k)(A_k+1..A_j)
PRINT-OPTIMAL-PARENS(s, i, j)  reads the parenthesisation back from s

Matrix A_i (CLRS 1-based) has size p[i-1] x p[i]. In code the matrices are 0-based:
matrix t is p[t] x p[t+1], and m[i][j], s[i][j] cover matrices i..j with 0 <= i <= j < n.
s[i][j] = k means the split is (i..k)(k+1..j), also 0-based.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

Matrix = List[List[int]]


@dataclass
class Counter:
    checks: int = 0     # split points k examined


def matrix_chain_order(p: Sequence[int], cnt: Optional[Counter] = None,
                       on_step: Optional[Callable] = None) -> Tuple[List[List[int]], List[List[int]]]:
    """CLRS: MATRIX-CHAIN-ORDER(p, n). Fills m and s by increasing chain length l.
    on_step(event, i, j, k, q, m, s) is an optional hook: events 'try' (one split k) and 'set' (cell done)."""
    n = len(p) - 1
    m = [[0] * n for _ in range(n)]                 # CLRS: m[i, i] = 0, a single matrix costs nothing
    s = [[0] * n for _ in range(n)]
    for l in range(2, n + 1):                       # CLRS: for l = 2 to n (chain length)
        for i in range(0, n - l + 1):
            j = i + l - 1
            m[i][j] = None                          # CLRS: m[i, j] = infinity
            for k in range(i, j):                   # CLRS: for k = i to j - 1
                q = m[i][k] + m[k + 1][j] + p[i] * p[k + 1] * p[j + 1]
                if cnt:
                    cnt.checks += 1
                if on_step:
                    on_step("try", i, j, k, q, m, s)
                if m[i][j] is None or q < m[i][j]:  # strict: the first best k wins ties
                    m[i][j] = q
                    s[i][j] = k
            if on_step:
                on_step("set", i, j, s[i][j], m[i][j], m, s)
    return m, s


def optimal_parens(s: Sequence[Sequence[int]], i: int, j: int, names: Optional[Sequence[str]] = None) -> str:
    """CLRS: PRINT-OPTIMAL-PARENS(s, i, j), returning the string instead of printing it."""
    if i == j:
        return names[i] if names else f"A{i + 1}"
    k = s[i][j]
    return "(" + optimal_parens(s, i, k, names) + optimal_parens(s, k + 1, j, names) + ")"


def left_to_right_cost(p: Sequence[int]) -> int:
    """Cost of the naive order ((A1 A2) A3) ... An."""
    return sum(p[0] * p[k] * p[k + 1] for k in range(1, len(p) - 1))


def multiply(a: Matrix, b: Matrix, cnt: Optional[List[int]] = None) -> Matrix:
    """Plain triple-loop product; cnt[0] counts scalar multiplications (rows * inner * cols)."""
    rows, inner, cols = len(a), len(b), len(b[0])
    if cnt is not None:
        cnt[0] += rows * inner * cols
    return [[sum(a[r][t] * b[t][c] for t in range(inner)) for c in range(cols)] for r in range(rows)]


def chain_multiply(mats: Sequence[Matrix], s: Sequence[Sequence[int]], i: int, j: int,
                   cnt: Optional[List[int]] = None) -> Matrix:
    """Multiply mats[i..j] in the order recorded in s."""
    if i == j:
        return mats[i]
    k = s[i][j]
    return multiply(chain_multiply(mats, s, i, k, cnt), chain_multiply(mats, s, k + 1, j, cnt), cnt)


@dataclass(frozen=True)
class Stage:
    name: str
    role: str
    rows: int
    cols: int


def load(path: Path) -> List[Stage]:
    with open(path, newline="") as f:
        stages = [Stage(r["name"], r["role"], int(r["rows"]), int(r["cols"])) for r in csv.DictReader(f)]
    for a, b in zip(stages, stages[1:]):
        if a.cols != b.rows:
            raise ValueError(f"{a.name} and {b.name} cannot be multiplied")
    return stages


def dims(stages: Sequence[Stage]) -> List[int]:
    return [stages[0].rows] + [st.cols for st in stages]


def main() -> None:
    stages = load(Path(__file__).resolve().parents[1] / "data" / "scoring_pipeline.csv")
    p = dims(stages)
    n = len(stages)
    c = Counter()
    m, s = matrix_chain_order(p, c)
    print(f"Matrices: {n}  p = {' '.join(map(str, p))}")
    print(f"Optimal order: {optimal_parens(s, 0, n - 1)}")
    print(f"Scalar multiplications: {m[0][n - 1]} (left to right: {left_to_right_cost(p)})")
    print(f"First split: after A{s[0][n - 1] + 1}")
    print(f"Subproblems: {n * (n - 1) // 2}  Split checks: {c.checks}")


if __name__ == "__main__":
    main()
