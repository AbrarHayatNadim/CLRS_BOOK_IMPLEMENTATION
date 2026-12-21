import random
import unittest
from itertools import permutations
from pathlib import Path

from hungarian import hungarian, load


def brute(cost):
    n = len(cost)
    return min((sum(cost[i][p[i]] for i in range(n)) for p in permutations(range(n))), default=0)


class HungarianTests(unittest.TestCase):
    def check(self, cost):
        n = len(cost)

        def hook(event, info, st):
            yl, yr = st["yl"], st["yr"]
            for l in range(n):                         # labelling stays feasible at every step
                for r in range(n):
                    self.assertLessEqual(yl[l] + yr[r], cost[l][r])
            for l, r in enumerate(st["mate_l"]):       # matched pairs are always tight
                if r != -1:
                    self.assertEqual(yl[l] + yr[r], cost[l][r])
            if event == "relabel":
                self.assertGreater(info[0], 0)

        mate, total, yl, yr, _ = hungarian(cost, hook)
        self.assertEqual(sorted(mate), list(range(n)), "perfect matching")
        self.assertEqual(total, sum(cost[i][mate[i]] for i in range(n)))
        self.assertEqual(total, sum(yl) + sum(yr), "cost equals the label sum (duality)")
        return total

    def test_edges(self):
        self.assertEqual(hungarian([])[1], 0)
        self.assertEqual(hungarian([[7]])[:2], ([0], 7))
        self.assertEqual(self.check([[5, 5], [5, 5]]), 10)              # all ties
        self.assertEqual(self.check([[1, 2], [1, 9]]), 3)                # both prefer column 0
        self.assertEqual(self.check([[0, -3], [-4, 2]]), -7)             # negative costs are fine

    def test_random_vs_brute_force(self):
        rng = random.Random(12)
        for trial in range(400):
            n = rng.randint(1, 7)
            hi = rng.choice([3, 10, 100])
            cost = [[rng.randint(0, hi) for _ in range(n)] for _ in range(n)]
            self.assertEqual(self.check(cost), brute(cost), f"trial {trial}")

    def test_travel_cost(self):
        auditors, sites, cost = load(Path(__file__).resolve().parents[1] / "data" / "travel_cost.csv")
        mate, total, yl, yr, relabels = hungarian(cost)
        self.assertEqual([sites[r] for r in mate], ["Melaka", "Klang", "Shah Alam", "Ipoh", "Seremban"])
        self.assertEqual(total, 390)
        self.assertEqual(brute(cost), 390)
        self.assertEqual(relabels, 3)
        self.assertEqual((yl, yr), ([70, 90, 100, 50, 170], [-10, 0, -50, 0, -30]))


if __name__ == "__main__":
    unittest.main()
