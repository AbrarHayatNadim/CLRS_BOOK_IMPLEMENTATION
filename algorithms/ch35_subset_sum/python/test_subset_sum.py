import math
import random
import unittest
from fractions import Fraction
from pathlib import Path

from subset_sum import approx_subset_sum, brute_force, exact_subset_sum, load, merge_lists, trim


class SubsetSumTests(unittest.TestCase):
    def test_clrs_example(self):
        # CLRS 35.5: S = <104, 102, 201, 101>, t = 308, eps = 0.40 gives z* = 302 (optimum 307).
        self.assertEqual(approx_subset_sum([104, 102, 201, 101], 308, Fraction(2, 5))[0], 302)
        self.assertEqual(exact_subset_sum([104, 102, 201, 101], 308)[0], 307)
        L = [(y, ()) for y in (10, 11, 12, 15, 20, 21, 22, 23, 24, 29)]
        self.assertEqual([y for y, _ in trim(L, Fraction(1, 10))], [10, 12, 15, 20, 23, 29])   # CLRS TRIM example

    def test_edges(self):
        self.assertEqual(exact_subset_sum([], 10), (0, ()))
        self.assertEqual(approx_subset_sum([], 10, Fraction(1, 2)), (0, ()))
        self.assertEqual(exact_subset_sum([50], 10), (0, ()))              # nothing fits
        self.assertEqual(exact_subset_sum([10], 10), (10, (0,)))
        self.assertEqual(exact_subset_sum([5, 5, 5], 12)[0], 10)           # duplicates
        self.assertEqual([y for y, _ in merge_lists([(0, ()), (5, (0,))], [(5, (1,)), (7, (1,))])], [0, 5, 7])

    def test_random_vs_brute_force(self):
        rng = random.Random(355)
        for trial in range(500):
            n = rng.randint(1, 10)
            S = [rng.randint(1, 1000) for _ in range(n)]
            t = rng.randint(1, sum(S))
            eps = Fraction(rng.randint(1, 9), 10)
            opt = brute_force(S, t)
            ex = exact_subset_sum(S, t)
            ap = approx_subset_sum(S, t, eps)
            self.assertEqual(ex[0], opt)
            for z, idx in (ex, ap):
                self.assertEqual(z, sum(S[i] for i in idx))                 # the reported invoices add up
                self.assertEqual(len(idx), len(set(idx)))
                self.assertLessEqual(z, t)                                 # never above the deposit
            self.assertLessEqual(ap[0], opt)
            self.assertGreaterEqual(ap[0], (1 - eps) * opt)                 # z* >= (1 - eps) y*
            self.assertLessEqual(opt, (1 + eps) * ap[0])                    # Theorem 35.8: y*/z* <= 1 + eps

    def test_trimmed_lists_stay_small(self):
        rng = random.Random(7)
        S = [rng.randint(1, 10 ** 6) for _ in range(40)]
        t = sum(S) // 2
        eps = Fraction(1, 5)
        biggest = [0]
        z, _ = approx_subset_sum(S, t, eps, lambda i, L, p, m, tr, k: biggest.__setitem__(0, max(biggest[0], len(k))))
        # |L_i| <= log_{1+eps/2n} t + 2 (CLRS proof of Theorem 35.8)
        self.assertLessEqual(biggest[0], math.log(t) / math.log(1 + float(eps) / (2 * len(S))) + 2)
        self.assertLess(biggest[0], 2 ** 20)

    def test_reconciliation(self):
        d = Path(__file__).resolve().parents[1] / "data"
        c = load(d / "open_invoices.csv", d / "deposit.csv")
        sizes = []
        ex = exact_subset_sum(c.amounts, c.deposit, lambda i, L, p, m, tr, k: sizes.append(len(k)))
        self.assertEqual((ex[0], [c.ids[i] for i in ex[1]]), (7990, ["INV-102", "INV-104", "INV-105", "INV-106"]))
        self.assertEqual(sizes, [2, 4, 7, 14, 22, 43])
        sizes = []
        ap = approx_subset_sum(c.amounts, c.deposit, c.eps, lambda i, L, p, m, tr, k: sizes.append(len(k)))
        self.assertEqual((ap[0], [c.ids[i] for i in ap[1]]), (7890, ["INV-103", "INV-104", "INV-105", "INV-106"]))
        self.assertEqual(sizes, [2, 3, 3, 6, 6, 12])


if __name__ == "__main__":
    unittest.main()
