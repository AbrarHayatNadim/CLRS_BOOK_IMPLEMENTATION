import random
import unittest
from pathlib import Path

from randomized_select import LCG, Stats, load, randomized_select, select


class RandomizedSelectTests(unittest.TestCase):
    def test_lcg_matches_java(self):
        g = LCG(7)
        self.assertEqual([g.randint(0, 9) for _ in range(8)], [8, 1, 3, 3, 5, 9, 4, 4])
        self.assertEqual(g.state, 5940934178883179151)

    def test_edges(self):
        self.assertEqual(select([42], 1), 42)
        self.assertEqual(select([2, 1], 1), 1)
        self.assertEqual(select([2, 1], 2), 2)
        self.assertEqual(select([5, 5, 5, 5], 3), 5)
        with self.assertRaises(ValueError):
            select([], 1)
        with self.assertRaises(ValueError):
            select([1, 2, 3], 4)
        with self.assertRaises(ValueError):
            select([1, 2, 3], 0)

    def test_every_rank_random(self):
        rng = random.Random(17)
        for n in range(1, 40):
            a = [rng.randint(0, 15) for _ in range(n)]
            ref = sorted(a)
            for i in range(1, n + 1):
                for seed in (1, 2030):
                    self.assertEqual(select(a, i, seed=seed), ref[i - 1])

    def test_partition_invariant_after_select(self):
        rng = random.Random(3)
        for _ in range(50):
            a = [rng.randint(0, 99) for _ in range(25)]
            i = rng.randint(1, 25)
            b = list(a)
            x = randomized_select(b, 0, 24, i, rng=LCG(5))
            self.assertEqual(sorted(b), sorted(a))          # a permutation
            q = b.index(x) if b.count(x) == 1 else None
            if q is not None:                                 # answer ends at its sorted rank
                self.assertEqual(q, i - 1)

    def test_deterministic(self):
        a = list(range(30, 0, -1))
        s1, s2 = Stats(), Stats()
        select(a, 10, stats=s1); select(a, 10, stats=s2)
        self.assertEqual((s1.partitions, s1.comparisons), (s2.partitions, s2.comparisons))

    def test_listings(self):
        L = load(Path(__file__).resolve().parents[1] / "data" / "listings.csv")
        s = Stats()
        m = select(L, 5, key=lambda x: x.price_k, stats=s)
        self.assertEqual((m.id, m.price_k), ("L8", 590))
        self.assertEqual((s.partitions, s.comparisons), (3, 14))
        self.assertEqual(m.price_k, sorted(x.price_k for x in L)[4])


if __name__ == "__main__":
    unittest.main()
