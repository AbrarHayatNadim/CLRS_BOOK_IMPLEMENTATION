import math
import random
import unittest
from pathlib import Path

from modular_linear_equations import extended_euclid, load, modular_linear_equation_solver


def brute(a, b, n):
    return [x for x in range(n) if (a * x - b) % n == 0]


class ModularLinearEquationTests(unittest.TestCase):
    def test_clrs_example(self):
        sol = modular_linear_equation_solver(14, 30, 100)            # CLRS: 14x = 30 (mod 100)
        self.assertEqual(sol.xs, [95, 45])
        self.assertEqual(sol.d, 2)

    def test_edges(self):
        self.assertEqual(modular_linear_equation_solver(0, 0, 1).xs, [0])
        self.assertEqual(modular_linear_equation_solver(0, 0, 5).xs, [0, 1, 2, 3, 4])   # every x works
        self.assertEqual(modular_linear_equation_solver(0, 3, 5).xs, [])
        self.assertEqual(modular_linear_equation_solver(7, 3, 1).xs, [0])
        self.assertEqual(modular_linear_equation_solver(-3, 4, 7).xs, brute(-3, 4, 7))  # negative a reduced mod n
        with self.assertRaises(ValueError):
            modular_linear_equation_solver(1, 1, 0)

    def test_exhaustive_small_vs_brute_force(self):
        for n in range(1, 41):
            for a in range(0, n):
                for b in range(0, n):
                    sol = modular_linear_equation_solver(a, b, n)
                    self.assertEqual(sorted(sol.xs), brute(a, b, n))
                    if sol.xs:
                        self.assertEqual(len(sol.xs), math.gcd(a, n))    # exactly d solutions

    def test_random_large(self):
        rng = random.Random(31)
        for _ in range(500):
            n = rng.randint(1, 10 ** 15)
            g = rng.choice([1, 2, 3, 4, 6, 12])
            a, b = rng.randint(0, n - 1) * g, rng.randint(0, n - 1) * g
            d = math.gcd(a % n, n)
            if d > 1000:
                continue                                              # keep the solution list small
            sol = modular_linear_equation_solver(a, b, n)
            self.assertEqual(sol.d, d)
            if (b % n) % d == 0:
                self.assertEqual(len(sol.xs), d)
                for x in sol.xs:
                    self.assertEqual((a * x - b) % n, 0)
            else:
                self.assertEqual(sol.xs, [])

    def test_extended_euclid_rows(self):
        rows = []
        self.assertEqual(extended_euclid(14, 100, rows), (2, -7, 1))
        self.assertEqual([r[:2] for r in rows], [(14, 100), (100, 14), (14, 2), (2, 0)])

    def test_real_cases(self):
        cases = load(Path(__file__).resolve().parents[1] / "data" / "congruences.csv")
        got = [sorted(modular_linear_equation_solver(c.a, c.b, c.n).xs) for c in cases]
        self.assertEqual(got, [[45, 95], [1, 4, 7, 10], [], [6]])


if __name__ == "__main__":
    unittest.main()
