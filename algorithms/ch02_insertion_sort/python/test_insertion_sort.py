import random
import unittest
from pathlib import Path

from insertion_sort import Stats, insertion_sort, load


class InsertionSortTests(unittest.TestCase):
    def test_edges(self):
        for a in ([], [1], [2, 1], [1, 1], [3, 2, 1]):
            b = list(a); insertion_sort(b)
            self.assertEqual(b, sorted(a))

    def test_random(self):
        rng = random.Random(1)
        for n in range(60):
            a = [rng.randint(-9, 9) for _ in range(n)]
            b = list(a); insertion_sort(b)
            self.assertEqual(b, sorted(a))
            c = list(a); insertion_sort(c, reverse=True)
            self.assertEqual(c, sorted(a, reverse=True))

    def test_stable(self):
        a = [(1, "a"), (0, "b"), (1, "c")]
        insertion_sort(a, key=lambda x: x[0])
        self.assertEqual(a, [(0, "b"), (1, "a"), (1, "c")])

    def test_watchlist(self):
        q = load(Path(__file__).resolve().parents[1] / "data" / "watchlist.csv")
        s = Stats(); insertion_sort(q, key=lambda x: x.change_pct, reverse=True, stats=s)
        self.assertEqual([x.ticker for x in q], ["AXIATA", "TENAGA", "CIMB", "MAYBANK", "IHH", "PCHEM", "GENTING"])
        self.assertEqual((s.comparisons, s.shifts), (14, 10))


if __name__ == "__main__":
    unittest.main()
