import random
import unittest
from pathlib import Path

from heapsort import Stats, build_max_heap, heapsort, is_max_heap, load, max_heapify, summary


class HeapsortTests(unittest.TestCase):
    def test_edges(self):
        for a in ([], [1], [2, 1], [1, 1], [3, 2, 1], [1, 2, 3], [5, 5, 5, 5]):
            b = list(a); heapsort(b)
            self.assertEqual(b, sorted(a))

    def test_random(self):
        rng = random.Random(6)
        for n in range(80):
            a = [rng.randint(-20, 20) for _ in range(n)]
            b = list(a); heapsort(b)
            self.assertEqual(b, sorted(a))

    def test_build_max_heap_property(self):
        rng = random.Random(7)
        for n in range(50):
            a = [rng.randint(0, 99) for _ in range(n)]
            build_max_heap(a)
            self.assertTrue(is_max_heap(a, n))

    def test_max_heapify_fixes_root(self):
        a = [1, 9, 8, 5, 6, 7, 3]          # both subtrees are heaps, the root is too small
        max_heapify(a, len(a), 0)
        self.assertTrue(is_max_heap(a, len(a)))
        self.assertEqual(a[0], 9)

    def test_comparison_bound(self):
        rng = random.Random(8)
        a = [rng.random() for _ in range(512)]
        s = Stats(); heapsort(a, stats=s)
        self.assertLessEqual(s.comparisons, 2 * 512 * 9 + 2 * 512)   # O(n lg n): at most ~2 n lg n

    def test_fridge_log(self):
        r = load(Path(__file__).resolve().parents[1] / "data" / "fridge_log.csv")
        out = summary(r)
        self.assertEqual([x.temp_c for x in r], [2.8, 3.1, 4.0, 4.6, 5.2, 6.4, 7.9, 8.3])
        self.assertEqual((out["min"], round(out["median"], 1), out["max"]), (2.8, 4.9, 8.3))
        self.assertEqual([x.time for x in out["excursions"]], ["08:00"])
        self.assertEqual((out["stats"].comparisons, out["stats"].swaps), (28, 21))


if __name__ == "__main__":
    unittest.main()
