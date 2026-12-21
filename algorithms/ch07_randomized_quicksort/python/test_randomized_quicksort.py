import random
import sys
import unittest
from pathlib import Path

from randomized_quicksort import SEED, Lcg, Stats, load, randomized_quicksort

sys.setrecursionlimit(10000)


class RandomizedQuicksortTests(unittest.TestCase):
    def test_lcg_reference_values(self):
        g = Lcg(2)        # fixed outputs: the Java tests check the very same numbers
        self.assertEqual([g.next() for _ in range(3)], [1649717740, 1969491882, 1484760456])

    def test_edges(self):
        for a in ([], [1], [2, 1], [1, 1], [3, 2, 1], [1, 2, 3], [4, 4, 4, 4]):
            b = list(a); randomized_quicksort(b, rng=Lcg(SEED))
            self.assertEqual(b, sorted(a))

    def test_random(self):
        rng = random.Random(12)
        for n in range(80):
            a = [rng.randint(-15, 15) for _ in range(n)]
            b = list(a); randomized_quicksort(b, rng=Lcg(n))
            self.assertEqual(b, sorted(a))

    def test_sorted_input_expected_cost(self):
        n = 1000
        plain = randomized_quicksort(list(range(n)))
        self.assertEqual(plain.comparisons, n * (n - 1) // 2)
        h = sum(1 / k for k in range(1, n + 1))
        expected = 2 * (n + 1) * h - 4 * n                  # CLRS: E[comparisons] = 2(n+1)H_n - 4n
        mean = sum(randomized_quicksort(list(range(n)), rng=Lcg(s)).comparisons for s in range(30)) / 30
        self.assertLess(abs(mean - expected) / expected, 0.10)

    def test_settlement_log(self):
        log = load(Path(__file__).resolve().parents[1] / "data" / "settlement_log.csv")
        plain = randomized_quicksort(list(log), key=lambda x: x.minutes)
        st = randomized_quicksort(log, key=lambda x: x.minutes, rng=Lcg(SEED))
        self.assertEqual([x.time for x in log], ["09:02", "09:05", "09:09", "09:11", "09:14", "09:20", "09:23", "09:31"])
        self.assertEqual((st.comparisons, plain.comparisons), (16, 26))
        self.assertEqual(randomized_quicksort(list(range(1000)), rng=Lcg(SEED)).comparisons, 10178)


if __name__ == "__main__":
    unittest.main()
