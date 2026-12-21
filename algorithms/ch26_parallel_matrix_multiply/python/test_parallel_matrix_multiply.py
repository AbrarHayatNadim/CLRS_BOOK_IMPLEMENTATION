import io
import random
import unittest
from contextlib import redirect_stdout

from parallel_matrix_multiply import (loop_cost, main, multiply, p_matrix_multiply, p_matrix_multiply_recursive,
                                      par_for, recursive_cost)


def rand_matrix(rng, n):
    return [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]


class ParallelMatrixMultiplyTests(unittest.TestCase):
    def test_one_by_one(self):
        C = [[5]]
        self.assertEqual(p_matrix_multiply([[2]], [[3]], C), (1, 1))
        self.assertEqual(C, [[11]])                        # C = C + A*B
        C = [[5]]
        self.assertEqual(p_matrix_multiply_recursive([[2]], [[3]], C), (1, 1))
        self.assertEqual(C, [[11]])

    def test_empty_and_bad_size(self):
        self.assertEqual(p_matrix_multiply([], [], []), (0, 0))
        with self.assertRaises(ValueError):
            p_matrix_multiply_recursive([[1] * 3] * 3, [[1] * 3] * 3, [[0] * 3 for _ in range(3)])

    def test_random_against_serial(self):
        rng = random.Random(7)
        for n in (1, 2, 3, 4, 5, 8, 16):
            A, B = rand_matrix(rng, n), rand_matrix(rng, n)
            C0 = rand_matrix(rng, n)
            expect = [[C0[i][j] + x for j, x in enumerate(row)] for i, row in enumerate(multiply(A, B))]
            C = [r[:] for r in C0]
            p_matrix_multiply(A, B, C)
            self.assertEqual(C, expect)
            if n & (n - 1) == 0:
                C = [r[:] for r in C0]
                p_matrix_multiply_recursive(A, B, C)
                self.assertEqual(C, expect)

    def test_work_span_formulas(self):
        rng = random.Random(3)
        for n in range(1, 13):
            A, B = rand_matrix(rng, n), rand_matrix(rng, n)
            self.assertEqual(p_matrix_multiply(A, B, [[0] * n for _ in range(n)]), loop_cost(n), n)
        for n in (1, 2, 4, 8, 16, 32):
            A, B = rand_matrix(rng, n), rand_matrix(rng, n)
            self.assertEqual(p_matrix_multiply_recursive(A, B, [[0] * n for _ in range(n)]), recursive_cost(n), n)

    def test_recurrences(self):
        for n in (2, 4, 8, 16, 1024):
            w, s = recursive_cost(n)
            hw, hs = recursive_cost(n // 2)
            lg = n.bit_length() - 1
            self.assertEqual(w, 8 * hw + 4 * n * n + 5)
            self.assertEqual(s, hs + 4 * lg + 5)

    def test_par_for(self):
        self.assertEqual(par_for([(1, 1)] * 5), (9, 4))
        self.assertEqual(par_for([(3, 3), (1, 1)]), (5, 4))

    def test_span_crossover(self):
        self.assertLess(loop_cost(64)[1], recursive_cost(64)[1])
        self.assertGreater(loop_cost(256)[1], recursive_cost(256)[1])

    def test_real_world_output(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        t = out.getvalue()
        self.assertIn("Sigma * W = 5620 13450 21280 12700; 5130 10170 15210 10575; 2200 1780 1360 1750; "
                      "3770 3610 3450 6275", t)
        self.assertIn("Growth: variance 156.84 %^2, volatility 12.52%", t)
        self.assertIn("Cautious: variance 29.92 %^2, volatility 5.47%", t)
        self.assertIn("work 79, span 8; P-MATRIX-MULTIPLY-RECURSIVE work 301, span 23", t)


if __name__ == "__main__":
    unittest.main()
