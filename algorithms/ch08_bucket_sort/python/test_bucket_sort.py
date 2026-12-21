import random
import unittest
from pathlib import Path

from bucket_sort import Stats, bucket_sort, load


class BucketSortTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(bucket_sort([]), [])
        self.assertEqual(bucket_sort([0.5]), [0.5])
        self.assertEqual(bucket_sort([0.2, 0.2, 0.1]), [0.1, 0.2, 0.2])
        self.assertEqual(bucket_sort([0.0, 0.999]), [0.0, 0.999])

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            bucket_sort([0.3, 1.0])

    def test_random(self):
        rng = random.Random(17)
        for n in range(80):
            a = [rng.random() for _ in range(n)]
            self.assertEqual(bucket_sort(a), sorted(a))

    def test_stable(self):
        a = [(0.42, "x"), (0.41, "y"), (0.42, "z")]
        self.assertEqual(bucket_sort(a, key=lambda t: t[0]), [(0.41, "y"), (0.42, "x"), (0.42, "z")])

    def test_uniform_input_is_linear(self):
        rng = random.Random(18)
        n = 5000
        s = Stats(); bucket_sort([rng.random() for _ in range(n)], stats=s)
        self.assertLess(s.comparisons, 2 * n)            # expected about n/2 comparisons: linear, not n lg n

    def test_skewed_input_degrades(self):
        n = 200
        s = Stats(); bucket_sort([0.5 + i / 100000 for i in range(n)][::-1], stats=s)   # all in one bucket
        self.assertEqual(s.largest_bucket, n)
        self.assertEqual(s.comparisons, n * (n - 1) // 2)    # insertion sort's worst case: Θ(n²)

    def test_risk_scores(self):
        apps = load(Path(__file__).resolve().parents[1] / "data" / "risk_scores.csv")
        s = Stats(); out = bucket_sort(apps, key=lambda a: a.score, stats=s)
        self.assertEqual([a.applicant_id for a in out], ["A02", "A07", "A04", "A09", "A05", "A08", "A01", "A10", "A03", "A06"])
        self.assertEqual((s.nonempty_buckets, s.largest_bucket, s.comparisons), (7, 3, 4))


if __name__ == "__main__":
    unittest.main()
