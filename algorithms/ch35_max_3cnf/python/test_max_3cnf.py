import itertools
import unittest
from fractions import Fraction
from pathlib import Path

from max_3cnf import (Lcg, SEED, expected_satisfied, load, max_3cnf_random, optimum, random_assignment,
                      repeated_runs, satisfied)


def random_3cnf(rng, n, m):
    clauses = []
    for _ in range(m):
        vs = []
        while len(vs) < 3:
            v = rng.randint(0, n - 1)
            if v not in vs:
                vs.append(v)
        clauses.append(tuple((v, rng.randint(0, 1) == 1) for v in vs))
    return clauses


class Max3CnfTests(unittest.TestCase):
    def test_lcg_matches_java(self):
        r = Lcg(1)
        self.assertEqual([r.next() for _ in range(3)], [908834774, 1093944153, 1392341196])

    def test_edges(self):
        self.assertEqual(max_3cnf_random(0, [], Lcg(1)), ([], 0))
        self.assertEqual(optimum(3, []), ([False] * 3, 0))
        c = [((0, False), (1, False), (2, False))]
        self.assertEqual(satisfied(c, [False, False, False]), [False])     # the only failing assignment
        self.assertEqual(satisfied(c, [False, False, True]), [True])
        self.assertEqual(expected_satisfied(c), 7 / 8)
        both = [((0, False), (1, False), (2, False)), ((0, True), (1, True), (2, True))]
        self.assertEqual(optimum(3, both)[1], 2)

    def test_exact_expectation_is_7_8(self):
        """Averaging over all 2^n equally likely assignments gives exactly 7m/8 satisfied clauses."""
        rng = Lcg(7)
        for trial in range(40):
            n = rng.randint(3, 7)
            m = rng.randint(1, 12)
            cl = random_3cnf(rng, n, m)
            total = sum(sum(satisfied(cl, x)) for x in itertools.product((False, True), repeat=n))
            self.assertEqual(Fraction(total, 2 ** n), Fraction(7 * m, 8))
            self.assertAlmostEqual(expected_satisfied(cl), 7 * m / 8)
            _, best = optimum(n, cl)
            self.assertGreaterEqual(best, 7 * m / 8)                          # some assignment beats the average
            self.assertLessEqual(best / expected_satisfied(cl), 8 / 7 + 1e-12)  # Theorem 35.6

    def test_monte_carlo_near_7_8(self):
        rng = Lcg(2024)
        cl = random_3cnf(rng, 8, 40)
        hist = repeated_runs(8, cl, rng, 4000)
        frac = sum(k * c for k, c in enumerate(hist)) / (4000 * 40)
        self.assertAlmostEqual(frac, 7 / 8, delta=0.01)
        ones = sum(random_assignment(1, rng)[0] for _ in range(4000))
        self.assertAlmostEqual(ones / 4000, 0.5, delta=0.03)                   # fair coin

    def test_roster(self):
        inst = load(Path(__file__).resolve().parents[1] / "data" / "roster_clauses.csv")
        self.assertEqual((len(inst.variables), len(inst.clauses)), (6, 10))
        rng = Lcg(SEED)
        x, k = max_3cnf_random(6, inst.clauses, rng)
        self.assertEqual(x, [False, True, False, True, False, False])
        self.assertEqual(k, 9)
        hist = repeated_runs(6, inst.clauses, rng, 1000)
        self.assertEqual(hist[7:], [11, 417, 394, 178])
        self.assertEqual(sum(i * c for i, c in enumerate(hist)), 8739)
        self.assertEqual(optimum(6, inst.clauses), ([False, False, True, False, True, False], 10))


if __name__ == "__main__":
    unittest.main()
