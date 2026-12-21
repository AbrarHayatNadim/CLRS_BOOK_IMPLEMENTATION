"""P-MATRIX-MULTIPLY and P-MATRIX-MULTIPLY-RECURSIVE (CLRS 4th ed., Section 26.2), applied to a real
problem: multiplying an asset covariance matrix by a matrix of model-portfolio weights, the core step of
a multi-core portfolio-risk calculation (portfolio variance = w^T (Sigma w)).

Both procedures compute C = C + A * B for n x n matrices.
  P-MATRIX-MULTIPLY:            parallel for i, parallel for j, serial for k: c_ij += a_ik * b_kj.
  P-MATRIX-MULTIPLY-RECURSIVE:  if n == 1: c11 += a11 * b11. Otherwise allocate a zeroed temporary D,
      spawn the 8 half-size products (4 into C, 4 into D), sync, then parallel-for add D into C.

The code runs serially but returns the exact work and span of its computation DAG under this
documented unit-cost model:
  * each scalar operation (multiply-add, add, zeroing) is one strand of cost 1;
  * a `parallel for` over m iterations is implemented, as in CLRS, by recursive halving: it adds
    m - 1 control strands to the work and ceil(lg m) to the span;
  * spawning the 8 recursive products and syncing is modelled as an 8-way fork tree: +7 work, +3 span.
Closed forms under this model (tested):
  loop version:      T1 = n^3 + n^2 - 1,          Tinf = n + 2 ceil(lg n)            -> Theta(n^3), Theta(n)
  recursive version: T1 = (40 n^3 - 28 n^2 - 5)/7, Tinf = 1 + 2L(L+1) + 5L, L = lg n -> Theta(n^3), Theta(lg^2 n)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

Cost = Tuple[int, int]                     # (work, span)
Matrix = List[List[int]]


def ceil_lg(m: int) -> int:
    return (m - 1).bit_length() if m > 1 else 0


def par_for(costs: Sequence[Cost]) -> Cost:
    """Cost of a parallel for whose iterations have the given costs (recursive-halving control)."""
    m = len(costs)
    if m == 0:
        return 0, 0
    return sum(w for w, _ in costs) + (m - 1), ceil_lg(m) + max(s for _, s in costs)


def seq(*costs: Cost) -> Cost:
    """Cost of running parts one after another."""
    return sum(w for w, _ in costs), sum(s for _, s in costs)


def p_matrix_multiply(A: Matrix, B: Matrix, C: Matrix, on_step: Optional[Callable] = None) -> Cost:
    """CLRS P-MATRIX-MULTIPLY: C = C + A*B. on_step(i, j, k) is called for every multiply-add."""
    n = len(A)
    rows = []
    for i in range(n):                                   # CLRS: parallel for i = 1 to n
        cells = []
        for j in range(n):                               # CLRS: parallel for j = 1 to n
            for k in range(n):                           # CLRS: for k = 1 to n (serial)
                C[i][j] += A[i][k] * B[k][j]
                if on_step:
                    on_step(i, j, k)
            cells.append((n, n))                         # n dependent multiply-adds
        rows.append(par_for(cells))
    return par_for(rows)


def _square_loop(n: int, body: Callable[[int, int], None]) -> Cost:
    """Nested parallel for over an n x n block, one unit-cost operation per cell."""
    rows = []
    for i in range(n):
        for j in range(n):
            body(i, j)
        rows.append(par_for([(1, 1)] * n))
    return par_for(rows)


def p_matrix_multiply_recursive(A: Matrix, B: Matrix, C: Matrix, n: Optional[int] = None,
                                a0=(0, 0), b0=(0, 0), c0=(0, 0), on_step: Optional[Callable] = None,
                                depth: int = 0) -> Cost:
    """CLRS P-MATRIX-MULTIPLY-RECURSIVE on the n x n blocks of A, B, C whose top-left corners are a0, b0, c0.
    n must be a power of 2. on_step(event, n, depth, info) is an optional hook ('spawn' and 'add' events)."""
    if n is None:
        n = len(A)
        if n & (n - 1):
            raise ValueError("n must be a power of 2")
    (ar, ac), (br, bc), (cr, cc) = a0, b0, c0
    if n == 1:                                           # CLRS: c11 = c11 + a11 * b11
        C[cr][cc] += A[ar][ac] * B[br][bc]
        return 1, 1
    D = [[0] * n for _ in range(n)]                      # CLRS: let D be a new n x n matrix
    init = _square_loop(n, lambda i, j: None)            # parallel for: d_ij = 0
    h = n // 2
    products = []
    # CLRS: spawn the 8 products; 4 accumulate into C, 4 into D
    for (T, t0, tag) in ((C, (cr, cc), "C"), (D, (0, 0), "D")):
        kk = 0 if tag == "C" else 1                      # C gets A_i1 * B_1j, D gets A_i2 * B_2j
        for i in range(2):
            for j in range(2):
                if on_step and depth == 0:
                    on_step("spawn", n, depth, (tag, i, j, kk))
                products.append(p_matrix_multiply_recursive(
                    A, B, T, h, (ar + i * h, ac + kk * h), (br + kk * h, bc + j * h),
                    (t0[0] + i * h, t0[1] + j * h), on_step, depth + 1))
    spawn = (sum(w for w, _ in products) + 7, 3 + max(s for _, s in products))   # 8-way fork, then sync
    if on_step and depth == 0:
        on_step("add", n, depth, None)

    def add(i, j):
        C[cr + i][cc + j] += D[i][j]                     # parallel for: c_ij = c_ij + d_ij
    return seq(init, spawn, _square_loop(n, add))


def loop_cost(n: int) -> Cost:
    return n ** 3 + n ** 2 - 1, n + 2 * ceil_lg(n)


def recursive_cost(n: int) -> Cost:
    L = n.bit_length() - 1
    return (40 * n ** 3 - 28 * n ** 2 - 5) // 7, 1 + 2 * L * (L + 1) + 5 * L


def multiply(A: Matrix, B: Matrix) -> Matrix:
    """Serial reference."""
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def portfolio_variances(cov: Matrix, w: Matrix, C: Matrix) -> List[int]:
    """Variance of portfolio j = w_j^T Sigma w_j = sum_i W[i][j] * (Sigma W)[i][j], in %^2 * 10^4."""
    n = len(cov)
    return [sum(w[i][j] * C[i][j] for i in range(n)) for j in range(len(w[0]))]


def main(path: Optional[str] = None) -> None:
    d = load(path or Path(__file__).resolve().parents[1] / "data" / "portfolio_risk.json")
    S, Wt = d["covariance"], d["weights"]
    n = len(S)
    C1 = [[0] * n for _ in range(n)]
    w1, s1 = p_matrix_multiply(S, Wt, C1)
    C2 = [[0] * n for _ in range(n)]
    w2, s2 = p_matrix_multiply_recursive(S, Wt, C2)
    assert C1 == C2
    print("Sigma * W =", "; ".join(" ".join(str(x) for x in row) for row in C1))
    for name, v in zip(d["portfolios"], portfolio_variances(S, Wt, C1)):
        print(f"{name}: variance {v / 10000:.2f} %^2, volatility {math.sqrt(v / 10000):.2f}%")
    print(f"n = {n}: P-MATRIX-MULTIPLY work {w1}, span {s1}; P-MATRIX-MULTIPLY-RECURSIVE work {w2}, span {s2}")
    for m in d["scaling_sizes"]:
        (lw, ls), (rw, rs) = loop_cost(m), recursive_cost(m)
        print(f"n = {m:4d}: loops span {ls:5d} parallelism {lw / ls:14.1f} | recursive span {rs:4d} "
              f"parallelism {rw / rs:14.1f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
