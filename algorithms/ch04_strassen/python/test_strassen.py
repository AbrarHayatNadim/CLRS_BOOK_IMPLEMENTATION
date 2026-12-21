import random
import unittest
from pathlib import Path

from strassen import Stats, load_matrix, strassen

DATA = Path(__file__).resolve().parents[1] / "data"


def reference(A, B):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]


class StrassenTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(strassen([], []), [])
        self.assertEqual(strassen([[3]], [[-4]]), [[-12]])
        self.assertEqual(strassen([[1, 2], [3, 4]], [[5, 6], [7, 8]]), [[19, 22], [43, 50]])
        with self.assertRaises(ValueError):
            strassen([[1, 2]], [[1], [2]])

    def test_random_against_reference(self):
        rng = random.Random(6)
        for n in range(1, 12):
            for _ in range(10):
                A = [[rng.randint(-20, 20) for _ in range(n)] for _ in range(n)]
                B = [[rng.randint(-20, 20) for _ in range(n)] for _ in range(n)]
                self.assertEqual(strassen(A, B), reference(A, B))

    def test_seven_products_per_level(self):
        # T(n) = 7 T(n/2): multiplications = 7^lg n; additions = 18 (n/2)^2 per call above the base case
        for n, mults, adds in ((1, 1, 0), (2, 7, 18), (4, 49, 198), (8, 343, 1674)):
            st = Stats()
            A = [[1] * n for _ in range(n)]
            strassen(A, A, st)
            self.assertEqual((st.multiplications, st.additions), (mults, adds))

    def test_itineraries(self):
        _, _, A = load_matrix(DATA / "origin_to_hub.csv")
        _, _, B = load_matrix(DATA / "hub_to_dest.csv")
        st = Stats()
        C = strassen(A, B, st)
        self.assertEqual(C, [[15, 23, 30, 31], [8, 12, 13, 14], [4, 5, 8, 10], [4, 6, 10, 7]])
        self.assertEqual(C, reference(A, B))
        self.assertEqual((st.multiplications, st.additions, st.calls), (49, 198, 57))


if __name__ == "__main__":
    unittest.main()
