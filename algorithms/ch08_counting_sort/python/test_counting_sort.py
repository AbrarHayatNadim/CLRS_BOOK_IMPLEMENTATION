import random
import unittest
from pathlib import Path

from counting_sort import MAX_GRADE, counting_sort, load


class CountingSortTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(counting_sort([], 3), [])
        self.assertEqual(counting_sort([2], 3), [2])
        self.assertEqual(counting_sort([0, 0, 0], 0), [0, 0, 0])
        self.assertEqual(counting_sort([3, 0, 3, 1], 3), [0, 1, 3, 3])

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            counting_sort([1, 7], 5)

    def test_random(self):
        rng = random.Random(13)
        for n in range(80):
            k = rng.randint(0, 12)
            a = [rng.randint(0, k) for _ in range(n)]
            self.assertEqual(counting_sort(a, k), sorted(a))

    def test_stable(self):
        rng = random.Random(14)
        a = [(rng.randint(0, 4), i) for i in range(60)]          # (key, arrival index)
        b = counting_sort(a, 4, key=lambda x: x[0])
        self.assertEqual(b, sorted(a, key=lambda x: x[0]))       # Python's sorted is stable
        self.assertEqual(b, sorted(a))                           # so ties stay in arrival order

    def test_loan_queue(self):
        apps = load(Path(__file__).resolve().parents[1] / "data" / "loan_queue.csv")
        out = counting_sort(apps, MAX_GRADE, key=lambda a: a.grade)
        self.assertEqual([a.app_id for a in out], ["L05", "L02", "L04", "L09", "L06", "L10", "L01", "L07", "L03", "L08"])
        self.assertEqual([a.app_id for a in apps][0], "L01")    # input untouched


if __name__ == "__main__":
    unittest.main()
