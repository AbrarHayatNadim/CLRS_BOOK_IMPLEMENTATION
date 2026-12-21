import math
import random
import unittest
from pathlib import Path

from euclid import Stats, common_cycle, euclid, lcm, load


class EuclidTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(euclid(0, 0), 0)
        self.assertEqual(euclid(7, 0), 7)
        self.assertEqual(euclid(0, 9), 9)
        self.assertEqual(euclid(1, 1), 1)
        self.assertEqual(euclid(30, 21), 3)       # CLRS example
        self.assertEqual(lcm(0, 5), 0)

    def test_random_vs_math_gcd(self):
        rng = random.Random(31)
        for _ in range(2000):
            a, b = rng.randint(0, 10 ** 12), rng.randint(0, 10 ** 12)
            self.assertEqual(euclid(a, b), math.gcd(a, b))
            if a and b:
                self.assertEqual(lcm(a, b), a * b // math.gcd(a, b))

    def test_exhaustive_small_vs_brute_force(self):
        for a in range(0, 60):
            for b in range(0, 60):
                brute = max((d for d in range(1, max(a, b) + 1) if a % d == 0 and b % d == 0), default=0)
                self.assertEqual(euclid(a, b), brute)

    def test_lame_bound_fibonacci(self):
        # Consecutive Fibonacci numbers are the worst case: EUCLID(F(k+1), F(k)) makes exactly k - 1 recursive calls.
        f = [0, 1]
        while len(f) < 40:
            f.append(f[-1] + f[-2])
        for k in range(2, 39):
            st = Stats(); euclid(f[k + 1], f[k], st)
            self.assertEqual(st.mods, k - 1)

    def test_payment_cycles(self):
        streams = load(Path(__file__).resolve().parents[1] / "data" / "payment_cycles.csv")
        st = Stats()
        L, folds = common_cycle([d for _, d in streams], st)
        self.assertEqual(L, 2730)
        self.assertEqual([g for _, _, g, _ in folds], [7, 6, 7])
        self.assertEqual((st.calls, st.mods), (12, 9))
        for _, d in streams:
            self.assertEqual(L % d, 0)


if __name__ == "__main__":
    unittest.main()
