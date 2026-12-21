import math
import random
import unittest
from pathlib import Path

from extended_euclid import extended_euclid, load, mod_inverse


class ExtendedEuclidTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(extended_euclid(0, 0), (0, 1, 0))
        self.assertEqual(extended_euclid(7, 0), (7, 1, 0))
        self.assertEqual(extended_euclid(99, 78), (3, -11, 14))      # CLRS Figure 31.1
        self.assertEqual(mod_inverse(1, 1), 0)
        with self.assertRaises(ValueError):
            mod_inverse(6, 9)

    def test_random_bezout(self):
        rng = random.Random(31)
        for _ in range(2000):
            a, b = rng.randint(0, 10 ** 15), rng.randint(0, 10 ** 15)
            d, x, y = extended_euclid(a, b)
            self.assertEqual(d, math.gcd(a, b))
            self.assertEqual(a * x + b * y, d)

    def test_inverse_vs_pow(self):
        rng = random.Random(7)
        for _ in range(2000):
            n = rng.randint(2, 10 ** 12)
            a = rng.randint(1, n - 1)
            if math.gcd(a, n) == 1:
                self.assertEqual(mod_inverse(a, n), pow(a, -1, n))
            else:
                with self.assertRaises(ValueError):
                    mod_inverse(a, n)

    def test_inverse_brute_force_small(self):
        for n in range(2, 60):
            for a in range(0, n):
                brute = [x for x in range(n) if a * x % n == 1]
                if brute:
                    self.assertEqual(mod_inverse(a, n), brute[0])
                else:
                    self.assertRaises(ValueError, mod_inverse, a, n)

    def test_toy_rsa_key(self):
        k = load(Path(__file__).resolve().parents[1] / "data" / "toy_rsa_key.json")
        phi = (k["p"] - 1) * (k["q"] - 1)
        self.assertEqual(extended_euclid(k["e"], phi), (1, -367, 2))
        d = mod_inverse(k["e"], phi)
        self.assertEqual(d, 2753)
        n = k["p"] * k["q"]
        for m in (0, 1, 65, 1234, n - 1):                            # the key really decrypts
            self.assertEqual(pow(pow(m, k["e"], n), d, n), m)


if __name__ == "__main__":
    unittest.main()
