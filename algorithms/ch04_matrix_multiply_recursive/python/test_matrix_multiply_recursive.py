import random
import unittest
from pathlib import Path

from matrix_multiply_recursive import Stats, load_matrix, matrix_multiply_recursive, multiply

DATA = Path(__file__).resolve().parents[1] / "data"


def reference(A, B):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]


class MatrixMultiplyRecursiveTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(multiply([], []), [])
        self.assertEqual(multiply([[3]], [[-4]]), [[-12]])
        I = [[1, 0], [0, 1]]
        M = [[2, -3], [5, 7]]
        self.assertEqual(multiply(I, M), M)
        with self.assertRaises(ValueError):
            multiply([[1, 2]], [[1], [2]])

    def test_accumulates_into_c(self):
        # CLRS computes C = C + A*B
        C = [[1, 1], [1, 1]]
        matrix_multiply_recursive([[1, 2], [3, 4]], [[5, 6], [7, 8]], C, 2)
        self.assertEqual(C, [[20, 23], [44, 51]])

    def test_random_against_reference(self):
        rng = random.Random(5)
        for n in range(1, 10):
            for _ in range(15):
                A = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
                B = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
                self.assertEqual(multiply(A, B), reference(A, B))

    def test_counts_power_of_two(self):
        for n, depth in ((1, 0), (2, 1), (4, 2), (8, 3)):
            st = Stats()
            A = [[1] * n for _ in range(n)]
            multiply(A, A, st)
            self.assertEqual(st.multiplications, n ** 3)                       # T(n) = 8 T(n/2)
            self.assertEqual(st.calls, sum(8 ** d for d in range(depth + 1)))   # 1 + 8 + 64 + ...
            self.assertEqual(st.max_depth, depth)

    def test_kitchen(self):
        _, _, orders = load_matrix(DATA / "orders.csv")
        _, _, recipe = load_matrix(DATA / "recipes.csv")
        st = Stats()
        need = multiply(orders, recipe, st)
        self.assertEqual(need, [[80, 80, 95, 160], [70, 80, 85, 135], [40, 115, 95, 80], [60, 65, 75, 120]])
        self.assertEqual([sum(c) for c in zip(*need)], [250, 340, 350, 495])
        self.assertEqual((st.multiplications, st.calls, st.max_depth), (64, 73, 2))


if __name__ == "__main__":
    unittest.main()
