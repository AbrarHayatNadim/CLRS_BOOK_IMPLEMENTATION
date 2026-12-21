import itertools
import random
import unittest
from fractions import Fraction
from pathlib import Path

from lp_rounding_vertex_cover import (approx_min_weight_vc, is_cover, load, optimal_weighted_cover, simplex_max,
                                      solve_vc_lp)

HALF = Fraction(1, 2)


def half_integral_lp_optimum(n, edges, w):
    """Independent check: the vertex-cover LP has a half-integral optimal vertex (Nemhauser-Trotter),
    so its optimum equals the best x in {0, 1/2, 1}^n."""
    best = None
    for x in itertools.product((Fraction(0), HALF, Fraction(1)), repeat=n):
        if all(x[u] + x[v] >= 1 for u, v in edges):
            val = sum(w[i] * x[i] for i in range(n))
            best = val if best is None else min(best, val)
    return best


class LpRoundingTests(unittest.TestCase):
    def test_simplex_textbook(self):
        # CLRS (29.53)-(29.57): maximise 3x1 + x2 + 2x3; optimum 28 at (8, 4, 0).
        y, _, v, _ = simplex_max([[1, 1, 3], [2, 2, 5], [4, 1, 2]], [30, 24, 36], [3, 1, 2])
        self.assertEqual(v, 28)
        self.assertEqual(y, [8, 4, 0])

    def test_edges(self):
        C, lp = approx_min_weight_vc(3, [], [5, 5, 5])
        self.assertEqual((C, lp.value), (set(), 0))
        C, lp = approx_min_weight_vc(2, [(0, 1)], [3, 5])
        self.assertEqual((C, lp.x, lp.value), ({0}, [1, 0], 3))
        C, lp = approx_min_weight_vc(3, [(0, 1), (1, 2), (0, 2)], [1, 1, 1])     # triangle: all halves
        self.assertEqual((lp.x, lp.value, C), ([HALF] * 3, Fraction(3, 2), {0, 1, 2}))
        self.assertEqual(sum(1 for _ in optimal_weighted_cover(3, [(0, 1), (1, 2), (0, 2)], [1, 1, 1])), 2)

    def test_random_vs_brute_force(self):
        rng = random.Random(354)
        for trial in range(200):
            n = rng.randint(1, 7)
            p = rng.random()
            edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
            w = [rng.randint(1, 20) for _ in range(n)]
            C, lp = approx_min_weight_vc(n, edges, w)
            # primal and dual feasibility, strong duality: an optimality certificate
            for u, v in edges:
                self.assertGreaterEqual(lp.x[u] + lp.x[v], 1)
            for v in range(n):
                self.assertTrue(0 <= lp.x[v] <= 1)
                self.assertIn(lp.x[v], (0, HALF, 1))                    # basic solutions are half-integral
                self.assertLessEqual(sum(lp.y[k] for k, e in enumerate(edges) if v in e), w[v])
            self.assertTrue(all(y >= 0 for y in lp.y))
            self.assertEqual(sum(w[v] * lp.x[v] for v in range(n)), lp.value)
            self.assertEqual(sum(lp.y), lp.value)
            self.assertEqual(lp.value, half_integral_lp_optimum(n, edges, w))
            opt = optimal_weighted_cover(n, edges, w)
            wc, wo = sum(w[v] for v in C), sum(w[v] for v in opt)
            self.assertTrue(is_cover(edges, C))
            self.assertTrue(is_cover(edges, opt))
            self.assertLessEqual(lp.value, wo)                         # relaxation is a lower bound
            self.assertLessEqual(wc, 2 * lp.value)                      # rounding at most doubles
            self.assertLessEqual(wc, 2 * wo)                            # Theorem 35.7

    def test_pipeline(self):
        d = Path(__file__).resolve().parents[1] / "data"
        net = load(d / "junctions.csv", d / "pipe_segments.csv")
        C, lp = approx_min_weight_vc(len(net.names), net.edges, net.weights)
        self.assertEqual(lp.x, [HALF, HALF, HALF, 1, 0, 0, HALF])
        self.assertEqual((lp.value, lp.pivots), (Fraction(61, 2), 8))
        self.assertEqual(sorted(net.names[v] for v in C), ["HOS", "MKT", "PMP", "RSV", "TPL"])
        self.assertEqual(sum(net.weights[v] for v in C), 57)
        opt = optimal_weighted_cover(len(net.names), net.edges, net.weights)
        self.assertEqual((sorted(net.names[v] for v in opt), sum(net.weights[v] for v in opt)), (["MKT", "PMP", "TPL"], 31))


if __name__ == "__main__":
    unittest.main()
