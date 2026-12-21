import random
import unittest
from pathlib import Path

from matrix_multiply import Stats, load_matrix, matrix_multiply

DATA = Path(__file__).resolve().parents[1] / "data"


def reference(A, B):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]


class MatrixMultiplyTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(matrix_multiply([[3]], [[4]]), [[12]])
        self.assertEqual(matrix_multiply([], [[1, 2]]), [])
        I = [[1, 0], [0, 1]]
        M = [[2, -3], [5, 7]]
        self.assertEqual(matrix_multiply(I, M), M)
        self.assertEqual(matrix_multiply(M, I), M)
        with self.assertRaises(ValueError):
            matrix_multiply([[1, 2]], [[1, 2]])

    def test_random_against_reference(self):
        rng = random.Random(4)
        for _ in range(200):
            p, q, r = rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 6)
            A = [[rng.randint(-9, 9) for _ in range(q)] for _ in range(p)]
            B = [[rng.randint(-9, 9) for _ in range(r)] for _ in range(q)]
            st = Stats()
            self.assertEqual(matrix_multiply(A, B, st), reference(A, B))
            self.assertEqual(st.multiplications, p * q * r)

    def test_associative_not_commutative(self):
        A, B, C = [[1, 2], [3, 4]], [[0, 1], [1, 0]], [[2, 0], [1, 1]]
        mm = matrix_multiply
        self.assertEqual(mm(mm(A, B), C), mm(A, mm(B, C)))
        self.assertNotEqual(mm(A, B), mm(B, A))

    def test_stress_test(self):
        _, _, H = load_matrix(DATA / "holdings.csv")
        _, _, S = load_matrix(DATA / "shocks.csv")
        st = Stats()
        E = matrix_multiply(H, S, st)
        self.assertEqual(E, [[-700, -1510, -200, -2410], [-1100, -340, -250, -640],
                             [-840, -790, -230, -1390], [-780, -640, -250, -1620]])
        self.assertEqual(st.multiplications, 64)


if __name__ == "__main__":
    unittest.main()
