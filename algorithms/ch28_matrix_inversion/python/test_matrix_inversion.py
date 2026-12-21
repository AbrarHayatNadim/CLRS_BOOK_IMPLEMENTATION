import random
import unittest
from pathlib import Path

from matrix_inversion import SingularMatrixError, invert, load, matmul, min_variance_weights

DATA = Path(__file__).resolve().parents[1] / "data" / "covariance.csv"


def is_identity(M, tol):
    return all(abs(M[i][j] - (1.0 if i == j else 0.0)) <= tol for i in range(len(M)) for j in range(len(M)))


class InversionTests(unittest.TestCase):
    def test_one_by_one(self):
        self.assertEqual(invert([[4.0]]), [[0.25]])

    def test_two_by_two_formula(self):
        a, b, c, d = 3.0, 1.0, 4.0, 2.0
        det = a * d - b * c
        inv = invert([[a, b], [c, d]])
        expect = [[d / det, -b / det], [-c / det, a / det]]
        for i in range(2):
            for j in range(2):
                self.assertAlmostEqual(inv[i][j], expect[i][j], places=12)

    def test_needs_pivoting(self):
        A = [[0.0, 2.0], [3.0, 1.0]]
        self.assertTrue(is_identity(matmul(A, invert(A)), 1e-12))

    def test_singular(self):
        with self.assertRaises(SingularMatrixError):
            invert([[1.0, 2.0], [2.0, 4.0]])

    def test_random_both_sides(self):
        rng = random.Random(3)
        for n in range(1, 8):
            for _ in range(15):
                A = [[rng.uniform(-5, 5) for _ in range(n)] for _ in range(n)]
                inv = invert(A)
                self.assertTrue(is_identity(matmul(A, inv), 1e-8))
                self.assertTrue(is_identity(matmul(inv, A), 1e-8))
                back = invert(inv)                       # (A^-1)^-1 = A
                for i in range(n):
                    for j in range(n):
                        self.assertAlmostEqual(back[i][j], A[i][j], delta=1e-6)

    def test_covariance(self):
        names, S = load(DATA)
        inv = invert(S)
        self.assertTrue(is_identity(matmul(S, inv), 1e-12))
        for i in range(4):                               # inverse of a symmetric matrix is symmetric
            for j in range(4):
                self.assertAlmostEqual(inv[i][j], inv[j][i], places=9)
        self.assertEqual(f"{inv[1][1]:.4f}", "440.1260")
        w, vol = min_variance_weights(inv)
        self.assertAlmostEqual(sum(w), 1.0, places=12)
        self.assertEqual([f"{100 * v:.2f}" for v in w], ["11.41", "83.79", "2.46", "2.34"])
        self.assertEqual(f"{100 * vol:.2f}", "4.40")

        def var(x):
            return sum(x[i] * S[i][j] * x[j] for i in range(4) for j in range(4))
        self.assertAlmostEqual(var(w), vol * vol, places=12)
        rng = random.Random(5)                           # no other fully invested portfolio has lower variance
        for _ in range(2000):
            r = [rng.uniform(-1, 1) for _ in range(4)]
            t = sum(r)
            if abs(t) < 1e-3:
                continue
            self.assertGreaterEqual(var([v / t for v in r]) + 1e-15, var(w))


if __name__ == "__main__":
    unittest.main()
