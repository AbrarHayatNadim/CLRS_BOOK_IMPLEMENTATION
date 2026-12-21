import random
import unittest
from pathlib import Path

from gradient_descent import GAMMA, T, closed_form, gradient, gradient_descent, load, loss

DATA = Path(__file__).resolve().parents[1] / "data" / "utilisation_defaults.csv"


class GradientDescentTests(unittest.TestCase):
    def test_bad_T(self):
        with self.assertRaises(ValueError):
            gradient_descent(lambda p: (0.0, 0.0), (0.0, 0.0), 0.1, 0)

    def test_zero_gradient_stays(self):
        avg, last = gradient_descent(lambda p: (0.0, 0.0), (1.5, -2.0), 0.1, 10)
        self.assertEqual((avg, last), ((1.5, -2.0), (1.5, -2.0)))

    def test_quadratic_bowl(self):
        # f = (w - 3)^2 + (b + 1)^2, gradient 2(w - 3), 2(b + 1): contraction factor 1 - 2 gamma
        avg, last = gradient_descent(lambda p: (2 * (p[0] - 3), 2 * (p[1] + 1)), (0.0, 0.0), 0.25, 60)
        self.assertAlmostEqual(last[0], 3.0, places=12)
        self.assertAlmostEqual(last[1], -1.0, places=12)

    def test_gradient_matches_finite_differences(self):
        d = load(DATA)
        rng = random.Random(6)
        for _ in range(20):
            p = (rng.uniform(-2, 2), rng.uniform(-2, 4))
            gw, gb = gradient(p, d.x, d.y)
            h = 1e-6
            nw = (loss((p[0] + h, p[1]), d.x, d.y) - loss((p[0] - h, p[1]), d.x, d.y)) / (2 * h)
            nb = (loss((p[0], p[1] + h), d.x, d.y) - loss((p[0], p[1] - h), d.x, d.y)) / (2 * h)
            self.assertAlmostEqual(gw, nw, places=5)
            self.assertAlmostEqual(gb, nb, places=5)

    def test_loss_decreases_and_converges_random(self):
        rng = random.Random(2)
        for _ in range(50):
            m = rng.randint(2, 12)
            x = [rng.uniform(-3, 3) for _ in range(m)]
            if max(x) - min(x) < 0.5:
                continue
            y = [rng.uniform(-5, 5) for _ in range(m)]
            # Hessian = 2 [[mean x^2, mean x], [mean x, 1]]; its largest eigenvalue L <= trace = 2 (mean x^2 + 1),
            # so gamma = 1 / L_bound is safely below 2 / L and every step decreases the loss
            gamma = 1.0 / (2.0 * (sum(v * v for v in x) / m + 1.0))
            seq = []
            avg, last = gradient_descent(lambda p: gradient(p, x, y), (0.0, 0.0), gamma, 4000,
                                         lambda t, p, g: seq.append(loss(p, x, y)))
            for a, b in zip(seq, seq[1:]):
                self.assertLessEqual(b, a + 1e-12)
            cw, cb = closed_form(x, y)
            self.assertAlmostEqual(last[0], cw, places=5)
            self.assertAlmostEqual(last[1], cb, places=5)
            self.assertLessEqual(loss(avg, x, y), seq[0] + 1e-12)   # the average is no worse than the start

    def test_credit_line(self):
        d = load(DATA)
        self.assertEqual(d.xbar, 45.0)
        seq = []
        avg, last = gradient_descent(lambda p: gradient(p, d.x, d.y), (0.0, 0.0), GAMMA, T,
                                     lambda t, p, g: seq.append(loss(p, d.x, d.y)))
        cw, cb = closed_form(d.x, d.y)
        self.assertEqual((f"{cw:.6f}", f"{cb:.6f}"), ("0.516667", "2.575000"))
        self.assertEqual((f"{last[0]:.6f}", f"{last[1]:.6f}"), ("0.516667", "2.574437"))
        self.assertEqual((f"{avg[0]:.6f}", f"{avg[1]:.6f}"), ("0.504365", "2.253195"))
        self.assertLess(abs(last[1] - cb), 1e-3)
        for a, b in zip(seq, seq[1:]):
            self.assertLess(b, a)                           # strictly decreasing on the real data
        # with many more iterations the last iterate matches the closed form to 1e-9
        _, far = gradient_descent(lambda p: gradient(p, d.x, d.y), (0.0, 0.0), GAMMA, 400)
        self.assertAlmostEqual(far[0], cw, places=9)
        self.assertAlmostEqual(far[1], cb, places=9)


if __name__ == "__main__":
    unittest.main()
