import random
import unittest
from pathlib import Path

from order_statistic_tree import OSTree, load, run


class OrderStatisticTreeTests(unittest.TestCase):
    def test_empty_and_single(self):
        t = OSTree()
        self.assertEqual(t.check(), 0)
        with self.assertRaises(IndexError):
            t.os_select(t.root, 1)
        n = t.insert(7)
        self.assertIs(t.os_select(t.root, 1), n)
        self.assertEqual(t.os_rank(n), 1)
        t.delete(n)
        self.assertEqual(t.root.size if t.root is not t.nil else 0, 0)
        t.check()

    def test_duplicates(self):
        t = OSTree()
        nodes = [t.insert(k) for k in (5, 5, 5, 1)]
        t.check()
        self.assertEqual(sorted(t.os_rank(x) for x in nodes), [1, 2, 3, 4])

    def test_random_operations(self):
        rng = random.Random(42)
        for trial in range(30):
            t, ref = OSTree(), []
            for _ in range(rng.randint(0, 250)):
                if ref and rng.random() < 0.4:
                    k = rng.choice(ref)
                    t.delete(t.search(k))
                    ref.remove(k)
                else:
                    k = rng.randint(0, 999)
                    if k in ref:
                        continue
                    t.insert(k)
                    ref.append(k)
                ref.sort()
                t.check()                                            # sizes + RB properties after every op
                self.assertEqual((t.root.size if ref else 0), len(ref))
            for i, k in enumerate(ref, start=1):
                self.assertEqual(t.os_select(t.root, i).key, k)      # i-th smallest
                self.assertEqual(t.os_rank(t.search(k)), i)          # rank inverts select

    def test_leaderboard(self):
        events = load(Path(__file__).resolve().parents[1] / "data" / "leaderboard.csv")
        lb, out = run(events)
        self.assertEqual(out, [
            "Teams: 8  Height: 3",
            "6th place (last finals spot): UTM +8.70%",
            "Rank of DU: 5 of 8",
            "After UKM posts +16.20%: rank of UKM 1, rank of DU 6, 6th place DU",
            "Top 3: UKM, USM, NSU  Rotations: 2"])
        lb.t.check()
        brute = sorted(lb.score, key=lambda tm: (-lb.score[tm], tm))
        self.assertEqual([lb.rank(tm) for tm in brute], list(range(1, 9)))   # against a plain sort


if __name__ == "__main__":
    unittest.main()
