import random
import unittest
from itertools import combinations
from pathlib import Path

from hash_functions import (P31, ShardedStore, UniversalHash, colliding_pairs, division, load, methods,
                            minstd_next, multiply_shift, shard_loads)


class HashFunctionTests(unittest.TestCase):
    def test_known_values_shared_with_java(self):
        self.assertEqual(division(7301024, 8), 0)
        self.assertEqual(division(7301024, 7), 7301024 % 7)
        self.assertEqual(multiply_shift(7301024, 3), 7)
        self.assertEqual(multiply_shift(123456789, 10), 747)
        self.assertEqual(multiply_shift(9_000_000_000_000_000_000, 14), 1369)   # overflows a Java long product
        self.assertEqual((minstd_next(1), minstd_next(2026)), (48271, 97797046))
        u = UniversalHash.from_seed(2026, 8)
        self.assertEqual((u.a, u.b, u(7301024), u(0), u(P31 - 1)), (97797047, 592151360, 3, 0, 1))

    def test_ranges_and_edges(self):
        rng = random.Random(25)
        u = UniversalHash.from_seed(5, 16)
        for _ in range(2000):
            k = rng.randrange(0, P31)
            self.assertTrue(0 <= division(k, 13) < 13)
            self.assertTrue(0 <= multiply_shift(k, 4) < 16)
            self.assertTrue(0 <= u(k) < 16)
        self.assertEqual(multiply_shift(0, 5), 0)
        with self.assertRaises(ValueError):
            multiply_shift(-1, 3)
        with self.assertRaises(ValueError):
            u(P31)

    def test_universal_family_exhaustive(self):
        # CLRS Theorem: for distinct keys k != l < p, at most |H|/m of the p(p-1) functions h_ab collide.
        p, m = 13, 4
        family = [UniversalHash(a, b, m, p) for a in range(1, p) for b in range(p)]
        for k, l in combinations(range(p), 2):
            bad = sum(1 for h in family if h(k) == h(l))
            self.assertLessEqual(bad, len(family) / m)

    def test_division_power_of_two_uses_low_bits(self):
        keys = [16 * i for i in range(1, 40)]       # patterned keys: all multiples of 16
        self.assertEqual(shard_loads(keys, lambda k: division(k, 8), 8), [39, 0, 0, 0, 0, 0, 0, 0])
        self.assertLess(max(shard_loads(keys, lambda k: division(k, 7), 7)), 10)   # a prime m spreads them

    def test_colliding_pairs(self):
        self.assertEqual(colliding_pairs([]), 0)
        self.assertEqual(colliding_pairs([1, 1, 1]), 0)
        self.assertEqual(colliding_pairs([12, 0]), 66)
        self.assertEqual(colliding_pairs([3, 2]), 4)

    def test_store_against_dict(self):
        rng = random.Random(250)
        for name, h in methods(8):
            st, ref = ShardedStore(h, 8), {}
            self.assertFalse(st.delete(42))          # deleting a missing key
            for _ in range(800):
                k, r = rng.randrange(0, 10 ** 6, 16), rng.random()
                if r < 0.45:
                    v = rng.randint(0, 99); st.put(k, v); ref[k] = v
                elif r < 0.7:
                    self.assertEqual(st.delete(k), ref.pop(k, None) is not None)
                else:
                    self.assertEqual(st.get(k), ref.get(k), name)
            self.assertEqual({k: v for b in st.buckets for k, v in b}, ref)
            self.assertEqual(sum(len(b) for b in st.buckets), len(ref))

    def test_accounts(self):
        keys = load(Path(__file__).resolve().parents[1] / "data" / "accounts.csv")
        got = [shard_loads(keys, h, 8) for _, h in methods(8)]
        self.assertEqual(got, [[12, 0, 0, 0, 0, 0, 0, 0], [1, 3, 0, 2, 1, 1, 3, 1], [0, 3, 1, 3, 1, 0, 4, 0]])
        self.assertEqual([colliding_pairs(x) for x in got], [66, 7, 12])


if __name__ == "__main__":
    unittest.main()
