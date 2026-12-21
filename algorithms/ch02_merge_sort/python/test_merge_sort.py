import random
import unittest
from itertools import combinations
from pathlib import Path

from merge_sort import Stats, Transaction, load_transactions, merge_sort, sorted_copy


def brute_inversions(a):
    return sum(1 for i, j in combinations(range(len(a)), 2) if a[i] > a[j])


class MergeSortTests(unittest.TestCase):
    def test_edge_cases(self):
        for a in ([], [1], [2, 1], [1, 1, 1], [3, 2, 1], list(range(10))):
            b = list(a); merge_sort(b)
            self.assertEqual(b, sorted(a))

    def test_random_against_builtin(self):
        rng = random.Random(42)
        for n in range(0, 200, 7):
            a = [rng.randint(-50, 50) for _ in range(n)]
            b, s = sorted_copy(a)
            self.assertEqual(b, sorted(a))
            self.assertEqual(s.inversions, brute_inversions(a))

    def test_stable_on_ties(self):
        items = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        b, _ = sorted_copy(items, key=lambda x: x[0])
        self.assertEqual(b, [(0, "b"), (0, "d"), (1, "a"), (1, "c")])

    def test_bank_feed(self):
        feed = load_transactions(Path(__file__).resolve().parents[1] / "data" / "transactions.csv")
        ledger, s = sorted_copy(feed, key=lambda t: t.time)
        self.assertEqual([t.txn_id for t in ledger], ["T7", "T4", "T2", "T6", "T1", "T8", "T3", "T5"])
        self.assertEqual(s.inversions, 15)


if __name__ == "__main__":
    unittest.main()
