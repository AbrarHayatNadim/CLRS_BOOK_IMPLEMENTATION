import itertools
import unittest
from collections import Counter
from pathlib import Path

from random_permutation import (CHI2_CRIT_X100, LCG, SEED, chi_square_x100, count_orders, fmt2, load,
                                naive_permute, randomly_permute)

DATA = Path(__file__).resolve().parents[1] / "data" / "branches.csv"


class Scripted:
    """A fake RANDOM that replays fixed choices, to enumerate every possible run."""

    def __init__(self, choices):
        self.choices = list(choices)

    def randint(self, lo, hi):
        c = self.choices.pop(0)
        assert lo <= c <= hi
        return c


class RandomPermutationTests(unittest.TestCase):
    def test_lcg_matches_java(self):
        g = LCG(7)
        self.assertEqual([g.randint(0, 9) for _ in range(8)], [8, 1, 3, 3, 5, 9, 4, 4])
        self.assertEqual(g.state, 5940934178883179151)

    def test_edges(self):
        for a in ([], ["x"]):
            b = list(a)
            randomly_permute(b, LCG(1))
            self.assertEqual(b, a)

    def test_every_order_exactly_once(self):
        # n!/1 choice sequences j_i in [i, n-1] map one-to-one onto the n! orders: exactly uniform
        for n in range(1, 7):
            seen = Counter()
            for choices in itertools.product(*[range(i, n) for i in range(n)]):
                a = list(range(n))
                randomly_permute(a, Scripted(choices))
                seen[tuple(a)] += 1
            self.assertEqual(len(seen), len(list(itertools.permutations(range(n)))))
            self.assertTrue(all(v == 1 for v in seen.values()))

    def test_naive_is_biased(self):
        # n^n = 27 equally likely runs for n = 3 cannot split evenly over 3! = 6 orders
        seen = Counter()
        for choices in itertools.product(range(3), repeat=3):
            a = [0, 1, 2]
            naive_permute(a, Scripted(choices))
            seen[tuple(a)] += 1
        self.assertEqual(sorted(seen.values()), [4, 4, 4, 5, 5, 5])

    def test_chi_square(self):
        self.assertEqual(chi_square_x100({1: 10, 2: 10}, 20), 0)
        self.assertEqual(chi_square_x100({1: 15, 2: 5}, 20), 500)        # (5^2 + 5^2) / 10 = 5.00
        self.assertEqual(fmt2(1592), "15.92")
        # over 200 seeds, a fair shuffle should fail the 5% test (5 df: 11.07) about 5% of the time
        fails = sum(chi_square_x100(count_orders(randomly_permute, 3, 6000, LCG(s)), 6000) > 1107 for s in range(200))
        self.assertLessEqual(fails, 20)

    def test_audit_order_and_stats(self):
        branches = load(DATA)
        rng = LCG(SEED)
        order = list(branches)
        randomly_permute(order, rng)
        self.assertEqual([c for c, _ in order], ["SBJ", "BSR", "SHA", "CHR", "KLS", "KLG"])
        self.assertEqual(sorted(order), sorted(branches))
        fy = count_orders(randomly_permute, 4, 120000, rng)
        nv = count_orders(naive_permute, 4, 120000, rng)
        self.assertEqual((min(fy.values()), max(fy.values()), chi_square_x100(fy, 120000)), (4910, 5119, 1592))
        self.assertEqual((min(nv.values()), max(nv.values()), chi_square_x100(nv, 120000)), (3625, 7179, 391826))
        self.assertLess(chi_square_x100(fy, 120000), CHI2_CRIT_X100)
        self.assertGreater(chi_square_x100(nv, 120000), CHI2_CRIT_X100)


if __name__ == "__main__":
    unittest.main()
