import random
import unittest
from pathlib import Path

from select_linear import Stats, load, nearest_rank, order_statistic, select


class SelectTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(order_statistic([7], 1), 7)
        self.assertEqual(order_statistic([3, 1, 2], 2), 2)
        self.assertEqual(order_statistic([5, 5, 5, 5, 5, 5, 5], 4), 5)
        for bad in (0, 4):
            with self.assertRaises(ValueError):
                order_statistic([1, 2, 3], bad)
        with self.assertRaises(ValueError):
            order_statistic([], 1)

    def test_every_rank_random_with_duplicates(self):
        rng = random.Random(5)
        for n in range(1, 60):
            a = [rng.randint(0, n // 2 + 1) for _ in range(n)]
            ref = sorted(a)
            for i in range(1, n + 1):
                self.assertEqual(order_statistic(a, i), ref[i - 1])

    def test_result_is_partitioned(self):
        rng = random.Random(8)
        for _ in range(40):
            n = rng.randint(1, 70)
            a = [rng.randint(0, 999) for _ in range(n)]
            i = rng.randint(1, n)
            b = list(a)
            x = select(b, 0, n - 1, i)
            self.assertEqual(sorted(b), sorted(a))                      # permutation
            self.assertTrue(all(v <= x for v in b[:i - 1]))             # everything before rank i is <= x
            self.assertTrue(all(v >= x for v in b[i:]))                 # everything after is >= x

    def test_linear_comparisons(self):
        # adversarial-ish inputs: sorted, reversed, organ pipe; comparisons stay below a constant times n
        for n in (100, 1000, 5000):
            for a in (list(range(n)), list(range(n, 0, -1)), list(range(n // 2)) + list(range(n // 2, 0, -1))):
                for i in (1, n // 2, n):
                    s = Stats()
                    order_statistic(a, i, stats=s)
                    self.assertLess(s.comparisons, 25 * n)

    def test_nearest_rank(self):
        self.assertEqual(nearest_rank(20, 95), 19)
        self.assertEqual(nearest_rank(20, 50), 10)
        self.assertEqual(nearest_rank(1, 99), 1)
        self.assertEqual(nearest_rank(100, 99), 99)

    def test_latency(self):
        reqs = load(Path(__file__).resolve().parents[1] / "data" / "latency.csv")
        s = Stats()
        x = order_statistic(reqs, nearest_rank(len(reqs), 95), key=lambda q: q.ms, stats=s)
        self.assertEqual((x.id, x.ms), ("R14", 410))
        self.assertEqual(x.ms, sorted(q.ms for q in reqs)[18])
        self.assertEqual((s.comparisons, s.calls), (106, 7))


if __name__ == "__main__":
    unittest.main()
