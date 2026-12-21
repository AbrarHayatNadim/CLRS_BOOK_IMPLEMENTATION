import random
import unittest
from pathlib import Path

from binary_counter import K, BinaryCounter, load


class BinaryCounterTests(unittest.TestCase):
    def test_edges(self):
        c = BinaryCounter(1)
        self.assertEqual(c.increment(), 1)
        self.assertEqual(c.value(), 1)
        self.assertEqual(c.increment(), 1)      # overflow: 1 -> 0, one flip, no set
        self.assertEqual(c.value(), 0)
        self.assertEqual(c.amortized[-1], 0)
        with self.assertRaises(ValueError):
            BinaryCounter(0)
        c = BinaryCounter(4, start=15)
        self.assertEqual(c.increment(), 4)      # all ones wrap to zero
        self.assertEqual(c.bits(), "0000")

    def test_random_invariants(self):
        rng = random.Random(40)
        for _ in range(300):
            k = rng.randint(1, 10)
            start = rng.randrange(1 << k)
            n = rng.randint(0, 80)
            c = BinaryCounter(k, start)
            phi0 = c.ones()
            for j in range(1, n + 1):
                phi_b = c.ones()
                cost = c.increment()
                self.assertEqual(c.value(), (start + j) % (1 << k))
                self.assertLessEqual(c.amortized[-1], 2)
                self.assertEqual(c.amortized[-1], cost + c.ones() - phi_b)
                # potential method: sum actual = sum amortized - Phi_end + Phi_0 <= 2j + Phi_0
                self.assertEqual(sum(c.costs), sum(c.amortized) - c.ones() + phi0)
                self.assertLessEqual(sum(c.costs), 2 * j + phi0)

    def test_aggregate_count_per_bit(self):
        for k in range(1, 9):
            for n in range(0, 1 << k):          # no overflow: bit i flips floor(n / 2^i) times
                c = BinaryCounter(k)
                for _ in range(n):
                    c.increment()
                self.assertEqual(c.flips_per_bit, [n >> i for i in range(k)])
                self.assertLess(sum(c.costs), 2 * n if n else 1)

    def test_brute_force_cost(self):
        for v in range(64):                     # cost = number of bits that differ between v and v+1
            c = BinaryCounter(6, v)
            self.assertEqual(c.increment(), bin(v ^ ((v + 1) % 64)).count("1"))

    def test_atm(self):
        txns = load(Path(__file__).resolve().parents[1] / "data" / "atm_withdrawals.csv")
        c = BinaryCounter(K)
        for _ in txns:
            c.increment()
        self.assertEqual(len(txns), 16)
        self.assertEqual((sum(c.costs), max(c.costs), c.value()), (31, 5, 16))
        self.assertEqual(c.flips_per_bit, [16, 8, 4, 2, 1, 0])
        self.assertEqual(c.bits(), "010000")


if __name__ == "__main__":
    unittest.main()
