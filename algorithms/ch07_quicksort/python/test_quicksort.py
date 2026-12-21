import random
import unittest
from pathlib import Path

from quicksort import Stats, load, partition, quicksort


class QuicksortTests(unittest.TestCase):
    def test_edges(self):
        for a in ([], [1], [2, 1], [1, 1], [3, 2, 1], [1, 2, 3], [4, 4, 4, 4]):
            b = list(a); quicksort(b)
            self.assertEqual(b, sorted(a))

    def test_random(self):
        rng = random.Random(7)
        for n in range(80):
            a = [rng.randint(-15, 15) for _ in range(n)]
            b = list(a); quicksort(b)
            self.assertEqual(b, sorted(a))

    def test_partition_invariant(self):
        rng = random.Random(8)
        for n in range(1, 40):
            a = [rng.randint(0, 20) for _ in range(n)]
            x = a[-1]
            q = partition(a, 0, n - 1)
            self.assertEqual(a[q], x)
            self.assertTrue(all(v <= x for v in a[:q]))
            self.assertTrue(all(v > x for v in a[q + 1:]))

    def test_sorted_input_is_worst_case(self):
        a = list(range(50))
        s = Stats(); quicksort(a, stats=s)
        self.assertEqual(s.comparisons, 50 * 49 // 2)   # Θ(n²): every partition is maximally unbalanced

    def test_products(self):
        items = load(Path(__file__).resolve().parents[1] / "data" / "products.csv")
        s = Stats(); quicksort(items, key=lambda x: x.price_rm, stats=s)
        self.assertEqual([x.price_rm for x in items], [19, 35, 49, 65, 79, 89, 129, 159])
        self.assertEqual(items[0].name, "USB-C cable")
        self.assertEqual((s.comparisons, s.swaps, s.partitions), (14, 13, 5))


if __name__ == "__main__":
    unittest.main()
