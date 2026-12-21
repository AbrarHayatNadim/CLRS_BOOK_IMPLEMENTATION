import random
import unittest
from pathlib import Path

from min_max import Stats, load, min_max, naive_comparisons


def bound(n):
    """Exact count used by the pairwise method: 3(n-1)/2 for odd n, 3n/2 - 2 for even n."""
    return 3 * (n - 1) // 2 if n % 2 else 3 * n // 2 - 2


class MinMaxTests(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError):
            min_max([])

    def test_small(self):
        self.assertEqual(min_max([7]), (0, 0))
        self.assertEqual(min_max([5, 2]), (1, 0))
        self.assertEqual(min_max([2, 5]), (0, 1))
        a = [4, 4, 4]
        lo, hi = min_max(a)
        self.assertEqual((a[lo], a[hi]), (4, 4))

    def test_random_against_builtin_and_count(self):
        rng = random.Random(9)
        for n in range(1, 80):
            a = [rng.randint(-20, 20) for _ in range(n)]
            s = Stats()
            lo, hi = min_max(a, stats=s)
            self.assertEqual((a[lo], a[hi]), (min(a), max(a)))
            self.assertEqual(s.comparisons, bound(n))
            self.assertLessEqual(s.comparisons, 3 * (n // 2))
            self.assertLessEqual(s.comparisons, naive_comparisons(n))

    def test_exhaustive_permutations(self):
        from itertools import permutations
        for p in permutations(range(6)):
            lo, hi = min_max(p)
            self.assertEqual((p[lo], p[hi]), (0, 5))

    def test_ticks(self):
        t = load(Path(__file__).resolve().parents[1] / "data" / "ticks.csv")
        s = Stats()
        lo, hi = min_max(t, key=lambda x: x.price, stats=s)
        self.assertEqual((t[lo].time, t[lo].price, t[hi].time, t[hi].price), ("12:00", 9.36, "15:00", 9.55))
        self.assertEqual((s.comparisons, naive_comparisons(len(t))), (13, 18))


if __name__ == "__main__":
    unittest.main()
