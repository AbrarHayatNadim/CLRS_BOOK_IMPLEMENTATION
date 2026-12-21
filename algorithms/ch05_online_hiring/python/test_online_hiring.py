import itertools
import unittest
from fractions import Fraction
from pathlib import Path

from online_hiring import LCG, SEED, best_k, fixed4, load, online_maximum, simulate, success_probability

DATA = Path(__file__).resolve().parents[1] / "data" / "offers.csv"


def exact_success(k, n):
    """Brute force over all n! orders."""
    perms = list(itertools.permutations(range(n)))
    wins = sum(p[online_maximum(k, p)] == n - 1 for p in perms)
    return Fraction(wins, len(perms))


class OnlineHiringTests(unittest.TestCase):
    def test_lcg_matches_java(self):
        g = LCG(7)
        self.assertEqual([g.randint(0, 9) for _ in range(8)], [8, 1, 3, 3, 5, 9, 4, 4])
        self.assertEqual(g.state, 5940934178883179151)

    def test_edges(self):
        self.assertEqual(online_maximum(0, [5]), 0)
        self.assertEqual(online_maximum(0, [1, 9, 3]), 0)            # k = 0 takes the first
        self.assertEqual(online_maximum(2, [9, 1, 3, 2]), 3)         # best was in the sample: forced to take the last
        self.assertEqual(online_maximum(1, [4, 4, 5]), 2)            # ties are not better
        for bad in ((0, []), (3, [1, 2, 3]), (-1, [1])):
            with self.assertRaises(ValueError):
                online_maximum(*bad)

    def test_formula_matches_brute_force(self):
        for n in range(1, 7):
            for k in range(n):
                self.assertAlmostEqual(success_probability(k, n), float(exact_success(k, n)), places=12)

    def test_lower_bound_and_best_k(self):
        import math
        for n in (10, 50, 100):
            for k in range(1, n):
                self.assertGreaterEqual(success_probability(k, n) + 1e-12, k / n * (math.log(n) - math.log(k)))
            self.assertGreater(success_probability(best_k(n), n), 1 / math.e - 0.01)
        self.assertEqual((best_k(10), best_k(100)), (3, 36))

    def test_simulation_close_to_theory(self):
        wins = simulate(8, 4000, LCG(5))
        for k in range(8):
            self.assertAlmostEqual(wins[k] / 4000, success_probability(k, 8), delta=0.03)

    def test_real_data(self):
        offers = load(DATA)
        rents = [r for _, r in offers]
        i = online_maximum(best_k(len(rents)), rents)
        self.assertEqual((i, rents[i]), (5, 2600))
        self.assertEqual(rents[i], max(rents))
        wins = simulate(10, 10000, LCG(SEED))
        self.assertEqual([fixed4(w, 10000) for w in wins],
                         ["0.1004", "0.2823", "0.3678", "0.3997", "0.4012", "0.3740", "0.3317", "0.2598", "0.1822",
                          "0.0995"])


if __name__ == "__main__":
    unittest.main()
