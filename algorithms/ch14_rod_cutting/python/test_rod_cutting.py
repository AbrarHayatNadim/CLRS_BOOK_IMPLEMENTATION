import itertools
import random
import unittest
from pathlib import Path

from rod_cutting import (Counter, bottom_up_cut_rod, cut_rod, cut_rod_solution, extended_bottom_up_cut_rod, load,
                         memoized_cut_rod)


def brute_force(p, n):
    """Best revenue over every way to cut: each of the n - 1 gaps is cut or not (2^(n-1) plans)."""
    if n == 0:
        return 0
    best = 0
    for mask in itertools.product((0, 1), repeat=n - 1):
        pieces, run = [], 1
        for cut in mask:
            if cut:
                pieces.append(run); run = 1
            else:
                run += 1
        pieces.append(run)
        best = max(best, sum(p[x - 1] for x in pieces))
    return best


class RodCuttingTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(bottom_up_cut_rod([], 0), 0)
        self.assertEqual(memoized_cut_rod([], 0), 0)
        self.assertEqual(cut_rod([], 0), 0)
        r, s = extended_bottom_up_cut_rod([5], 1)
        self.assertEqual((r, s, cut_rod_solution(s, 1)), ([0, 5], [0, 1], [1]))

    def test_against_brute_force(self):
        rng = random.Random(14)
        for _ in range(300):
            n = rng.randint(1, 10)
            p = [rng.randint(0, 30) for _ in range(n)]
            want = brute_force(p, n)
            self.assertEqual(cut_rod(p, n), want)
            self.assertEqual(memoized_cut_rod(p, n), want)
            self.assertEqual(bottom_up_cut_rod(p, n), want)
            r, s = extended_bottom_up_cut_rod(p, n)
            pieces = cut_rod_solution(s, n)
            self.assertEqual(sum(pieces), n)                         # the pieces use the whole bar
            self.assertEqual(sum(p[x - 1] for x in pieces), want)   # and earn the optimum
            for j in range(n + 1):                                   # every r[j] is optimal for length j
                self.assertEqual(r[j], brute_force(p, j))

    def test_call_counts(self):
        p = list(range(1, 11))
        c = Counter(); cut_rod(p, 10, c)
        self.assertEqual(c.calls, 2 ** 10)                           # exponential: 2^n calls
        c = Counter(); memoized_cut_rod(p, 10, c)
        self.assertEqual(c.calls, 1 + 10 * 11 // 2)                  # 1 + n(n+1)/2 calls
        c = Counter(); extended_bottom_up_cut_rod(p, 10, c)
        self.assertEqual(c.checks, 10 * 11 // 2)

    def test_steel_bar(self):
        p = load(Path(__file__).resolve().parents[1] / "data" / "steel_bar_prices.csv")
        c = Counter()
        r, s = extended_bottom_up_cut_rod(p, 8, c)
        self.assertEqual(r, [0, 8, 22, 36, 44, 58, 72, 80, 94])
        self.assertEqual(s, [0, 1, 2, 3, 1, 2, 3, 1, 2])
        self.assertEqual(cut_rod_solution(s, 8), [2, 3, 3])
        self.assertEqual(c.checks, 36)


if __name__ == "__main__":
    unittest.main()
