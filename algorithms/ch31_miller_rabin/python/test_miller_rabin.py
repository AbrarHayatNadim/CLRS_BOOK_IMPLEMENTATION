import math
import unittest
from pathlib import Path

from miller_rabin import SplitMix64, is_probable_prime, load, miller_rabin, pseudoprime, witness

CARMICHAEL = [561, 1105, 1729, 2465, 2821, 6601, 8911, 10585, 15841, 29341, 41041, 46657, 52633, 62745, 63973]


def is_prime(n):
    return n >= 2 and all(n % k for k in range(2, math.isqrt(n) + 1))


class MillerRabinTests(unittest.TestCase):
    def test_splitmix64_reference(self):
        g = SplitMix64(0)
        self.assertEqual(g.next_u64(), 0xE220A8397B1DCDAF)
        self.assertEqual(SplitMix64(82).randint(1, 560), 461)              # Java test checks the same value

    def test_small_values(self):
        rng = SplitMix64(1)
        self.assertEqual([n for n in range(-3, 30) if is_probable_prime(n, 10, rng)],
                         [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])

    def test_vs_trial_division(self):
        rng = SplitMix64(2026)
        for n in range(3, 20000, 2):
            self.assertEqual(miller_rabin(n, 10, rng).probably_prime, is_prime(n), n)

    def test_carmichael_fool_fermat_not_miller_rabin(self):
        rng = SplitMix64(9)
        for n in CARMICHAEL:
            self.assertFalse(is_prime(n))
            for a in range(2, 40):                                        # Fermat holds for every coprime base
                if math.gcd(a, n) == 1:
                    self.assertEqual(pow(a, n - 1, n), 1)
            self.assertTrue(pseudoprime(n))
            self.assertFalse(miller_rabin(n, 10, rng).probably_prime)

    def test_witness_never_lies_on_primes(self):
        for p in [3, 5, 7, 2521, 2609, 7919, 104729]:
            for a in range(1, min(p, 400)):
                self.assertFalse(witness(a, p))

    def test_witness_count_bound(self):
        # CLRS 31.8: for odd composite n, at least (n - 1)/2 bases in 1..n-1 are witnesses.
        for n in range(9, 1500, 2):
            if not is_prime(n):
                wits = sum(witness(a, n) for a in range(1, n))
                self.assertGreaterEqual(2 * wits, n - 1, n)

    def test_clrs_example_561(self):
        runs = []
        self.assertTrue(witness(7, 561, runs))
        self.assertEqual(runs[0].xs, [241, 298, 166, 67, 1])             # 67 is a non-trivial square root of 1
        self.assertEqual((runs[0].t, runs[0].u, runs[0].reason), (4, 35, "sqrt"))

    def test_real_data(self):
        cfg = load(Path(__file__).resolve().parents[1] / "data" / "key_candidates.json")
        rng = SplitMix64(cfg["seed"])
        out = [(n, pseudoprime(n), miller_rabin(n, cfg["rounds"], rng)) for n in cfg["candidates"]]
        self.assertEqual([n for n, _, v in out if v.probably_prime], [2609, 7919, 2521])
        self.assertEqual([v.witness for _, _, v in out], [461, None, 282, 648, None, 5036, 3617, None])
        self.assertEqual(sum(1 for _, f, v in out if f and not v.probably_prime), 4)


if __name__ == "__main__":
    unittest.main()
