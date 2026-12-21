import random
import unittest
from pathlib import Path

from least_squares import design_matrix, evaluate, least_squares, load, sse

DATA = Path(__file__).resolve().parents[1] / "data" / "mgs_yields.csv"


class LeastSquaresTests(unittest.TestCase):
    def test_too_few_points(self):
        with self.assertRaises(ValueError):
            least_squares([1.0, 2.0], [1.0, 2.0], 2)

    def test_dependent_columns(self):
        with self.assertRaises(ValueError):             # all t equal: columns 1 and t are parallel
            least_squares([2.0, 2.0, 2.0], [1.0, 2.0, 3.0], 1)

    def test_line_matches_closed_form(self):
        rng = random.Random(11)
        for m in range(2, 30):
            ts = [rng.uniform(0, 10) for _ in range(m)]
            ys = [rng.uniform(-5, 5) for _ in range(m)]
            c = least_squares(ts, ys, 1)
            tbar, ybar = sum(ts) / m, sum(ys) / m
            sxy = sum((t - tbar) * (y - ybar) for t, y in zip(ts, ys))
            sxx = sum((t - tbar) ** 2 for t in ts)
            slope = sxy / sxx
            self.assertAlmostEqual(c[1], slope, delta=1e-8)
            self.assertAlmostEqual(c[0], ybar - slope * tbar, delta=1e-8)

    def test_exact_polynomial_recovered(self):
        ts = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]
        ys = [2 - 3 * t + 0.5 * t * t for t in ts]
        c = least_squares(ts, ys, 2)
        for got, want in zip(c, [2.0, -3.0, 0.5]):
            self.assertAlmostEqual(got, want, places=9)
        self.assertAlmostEqual(sse(c, ts, ys), 0.0, places=18)

    def test_interpolation_when_square(self):
        ts, ys = [1.0, 2.0, 4.0], [3.0, -1.0, 2.0]
        c = least_squares(ts, ys, 2)                    # m = n: the fit passes through every point
        for t, y in zip(ts, ys):
            self.assertAlmostEqual(evaluate(c, t), y, places=9)

    def test_residual_orthogonal_and_optimal(self):
        ts, ys = load(DATA)
        c = least_squares(ts, ys, 2)
        A = design_matrix(ts, 2)
        r = [y - evaluate(c, t) for t, y in zip(ts, ys)]
        for j in range(3):                              # A^T r = 0
            self.assertAlmostEqual(sum(A[i][j] * r[i] for i in range(len(ts))), 0.0, places=9)
        best = sse(c, ts, ys)
        rng = random.Random(2)
        for _ in range(500):                            # any perturbation of c is worse
            d = [v + rng.uniform(-0.01, 0.01) for v in c]
            self.assertGreater(sse(d, ts, ys), best)

    def test_yield_curve(self):
        ts, ys = load(DATA)
        line, quad = least_squares(ts, ys, 1), least_squares(ts, ys, 2)
        self.assertEqual([f"{v:.6f}" for v in quad], ["2.994105", "0.136330", "-0.005808"])
        self.assertEqual(f"{sse(quad, ts, ys):.6f}", "0.002075")
        self.assertEqual(f"{sse(line, ts, ys):.6f}", "0.015018")
        self.assertLess(sse(quad, ts, ys), sse(line, ts, ys))   # nested model can only fit better
        self.assertEqual(f"{evaluate(quad, 4.0):.3f}", "3.447")


if __name__ == "__main__":
    unittest.main()
