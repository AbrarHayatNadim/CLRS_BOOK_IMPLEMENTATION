import random
import unittest
from pathlib import Path

from lup_decomposition import (SingularMatrixError, load, lu_decomposition, lup_decomposition, lup_solve, solve,
                               split_lu)

DATA = Path(__file__).resolve().parents[1] / "data" / "note_payoffs.csv"


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def matvec(A, x):
    return [sum(a * v for a, v in zip(row, x)) for row in A]


class LUPTests(unittest.TestCase):
    def assertClose(self, a, b, tol=1e-9):
        self.assertEqual(len(a), len(b))
        for u, v in zip(a, b):
            self.assertAlmostEqual(u, v, delta=tol * max(1.0, abs(v)))

    def test_one_by_one(self):
        self.assertClose(solve([[4.0]], [10.0]), [2.5])

    def test_clrs_style_example(self):
        A = [[1.0, 2.0, 0.0], [3.0, 4.0, 4.0], [5.0, 6.0, 3.0]]
        b = [3.0, 7.0, 8.0]
        x = solve(A, b)
        self.assertClose(matvec(A, x), b)

    def test_lu_without_pivoting(self):
        A = [[2.0, 3.0, 1.0, 5.0], [6.0, 13.0, 5.0, 19.0], [2.0, 19.0, 10.0, 23.0], [4.0, 10.0, 11.0, 31.0]]
        L, U = lu_decomposition(A)
        self.assertEqual(matmul(L, U), A)               # small integers: exact
        for i in range(4):
            self.assertEqual(L[i][i], 1.0)
            for j in range(i):
                self.assertEqual(U[i][j], 0.0)

    def test_pa_equals_lu_random(self):
        rng = random.Random(7)
        for n in range(1, 8):
            for _ in range(20):
                A = [[rng.uniform(-10, 10) for _ in range(n)] for _ in range(n)]
                a = [r[:] for r in A]
                pi = lup_decomposition(a)
                L, U = split_lu(a)
                PA = [A[pi[i]] for i in range(n)]
                for r1, r2 in zip(matmul(L, U), PA):
                    self.assertClose(r1, r2, 1e-9)
                for i in range(n):                       # partial pivoting keeps |l_ij| <= 1
                    for j in range(i):
                        self.assertLessEqual(abs(L[i][j]), 1.0 + 1e-12)
                xs = [rng.uniform(-5, 5) for _ in range(n)]
                self.assertClose(lup_solve(L, U, pi, matvec(A, xs)), xs, 1e-7)

    def test_singular(self):
        with self.assertRaises(SingularMatrixError):
            lup_decomposition([[1.0, 2.0], [2.0, 4.0]])

    def test_zero_pivot_needs_pivoting(self):
        A = [[0.0, 1.0], [1.0, 1.0]]
        with self.assertRaises(SingularMatrixError):    # LU-DECOMPOSITION cannot divide by a_11 = 0
            lu_decomposition(A)
        self.assertClose(solve(A, [2.0, 5.0]), [3.0, 2.0])

    def test_note_replication(self):
        scen, assets, A, notes, prices = load(DATA)
        self.assertEqual(assets, ["EQUITY", "BOND", "GOLD", "PUT100"])
        a = [r[:] for r in A]
        pi = lup_decomposition(a)
        self.assertEqual(pi, [3, 0, 2, 1])
        L, U = split_lu(a)
        b = notes["NOTE_PROTECT"]
        x = lup_solve(L, U, pi, b)
        self.assertClose(matvec(A, x), b)                  # the portfolio pays the note in every scenario
        self.assertClose(x, [0.5, 12.5 / 26, 0.0, 0.5])   # direct substitution: 0.5 EQ, 0.5 put, rest in bonds
        self.assertEqual(f"{sum(p * v for p, v in zip(prices, x)):.4f}", "99.5769")
        x2 = lup_solve(L, U, pi, notes["NOTE_BEAR"])       # reuse the factorisation for a second note
        self.assertClose(matvec(A, x2), notes["NOTE_BEAR"])
        self.assertEqual([f"{v:.4f}" for v in x2], ["-0.3095", "1.5179", "-0.2381", "0.4524"])
        L0, U0 = lu_decomposition(A)                       # plain LU also works here, but multipliers exceed 1
        self.assertGreater(max(abs(L0[i][j]) for i in range(4) for j in range(i)), 1.0)
        self.assertClose(lup_solve(L0, U0, [0, 1, 2, 3], b), x, 1e-9)


if __name__ == "__main__":
    unittest.main()
