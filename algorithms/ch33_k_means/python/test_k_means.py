import itertools
import random
import unittest
from pathlib import Path

from k_means import k_means, load, objective, sqdist

DATA = Path(__file__).resolve().parents[1] / "data" / "customers.csv"


class KMeansTests(unittest.TestCase):
    def test_bad_k(self):
        with self.assertRaises(ValueError):
            k_means([(0.0, 0.0)], 2)
        with self.assertRaises(ValueError):
            k_means([(0.0, 0.0)], 0)

    def test_single_point_and_k1(self):
        r = k_means([(2.0, 3.0)], 1)
        self.assertEqual(r.centers, [(2.0, 3.0)])
        pts = [(0.0, 0.0), (2.0, 0.0), (1.0, 3.0)]
        r = k_means(pts, 1)
        self.assertAlmostEqual(r.centers[0][0], 1.0)
        self.assertAlmostEqual(r.centers[0][1], 1.0)

    def test_k_equals_n(self):
        pts = [(0.0, 0.0), (5.0, 1.0), (2.0, 7.0)]
        self.assertEqual(k_means(pts, 3).objective, 0.0)

    def test_duplicates(self):
        pts = [(1.0, 1.0), (1.0, 1.0), (4.0, 4.0), (4.0, 4.0)]
        # both initial centers are (1, 1): every tie goes to center 0, so center 1's cluster is empty in round 1
        # and it stays put; in round 2 it wins the (1, 1) customers back
        r = k_means(pts, 2)
        self.assertEqual(r.assign, [1, 1, 0, 0])
        self.assertEqual(r.objective, 0.0)

    def test_objective_non_increasing_random(self):
        rng = random.Random(9)
        for _ in range(200):
            n = rng.randint(1, 25)
            pts = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(n)]
            k = rng.randint(1, n)
            seq = []
            k_means(pts, k, on_step=lambda ev, info: seq.append(info["f"]) if "f" in info else None)
            for a, b in zip(seq, seq[1:]):
                self.assertLessEqual(b, a + 1e-9)

    def test_fixed_point_and_vs_brute_force(self):
        rng = random.Random(4)
        for _ in range(60):
            n = rng.randint(2, 7)
            pts = [(float(rng.randint(0, 9)), float(rng.randint(0, 9))) for _ in range(n)]
            k = rng.randint(1, min(3, n))
            r = k_means(pts, k)
            for p, a in zip(pts, r.assign):              # every point is at a nearest center
                self.assertLessEqual(sqdist(p, r.centers[a]), min(sqdist(p, c) for c in r.centers) + 1e-12)
            best = float("inf")                          # the global optimum over all labelings is no worse
            for lab in itertools.product(range(k), repeat=n):
                cs = []
                for c in range(k):
                    mem = [p for p, a in zip(pts, lab) if a == c]
                    cs.append((sum(p[0] for p in mem) / len(mem), sum(p[1] for p in mem) / len(mem)) if mem else (0.0, 0.0))
                best = min(best, objective(pts, cs, list(lab)))
            self.assertLessEqual(best, r.objective + 1e-9)

    def test_customers_reference_run(self):
        names, pts = load(DATA)
        r = k_means(pts, 3)
        self.assertEqual(r.iterations, 3)
        self.assertEqual([f"{v:.4f}" for v in r.history], ["46.3300", "18.3559", "4.8550"])
        self.assertEqual([[n for n, a in zip(names, r.assign) if a == c] for c in range(3)],
                         [["C01", "C02", "C06", "C09"], ["C04", "C07", "C10", "C12"], ["C03", "C05", "C08", "C11"]])
        self.assertEqual([(f"{x:.4f}", f"{y:.4f}") for x, y in r.centers],
                         [("0.8500", "0.7250"), ("1.8500", "4.1250"), ("4.1500", "1.1500")])


if __name__ == "__main__":
    unittest.main()
