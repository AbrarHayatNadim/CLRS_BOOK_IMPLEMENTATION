import math
import random
import unittest
from pathlib import Path

from red_black_tree import BLACK, RED, RBTree, load, run_book


class RedBlackTreeTests(unittest.TestCase):
    def test_empty_and_single(self):
        t = RBTree()
        self.assertEqual(t.check(), 0)
        self.assertIsNone(t.maximum())
        n = t.insert(5)
        self.assertEqual(n.color, BLACK)               # root recoloured black
        self.assertEqual(t.check(), 1)
        t.delete(n)
        self.assertIs(t.root, t.nil)
        self.assertEqual(t.check(), 0)

    def test_sorted_inserts_stay_logarithmic(self):
        t = RBTree()
        for k in range(1, 1025):                       # the worst case for a plain BST
            t.insert(k)
        t.check()
        self.assertLessEqual(t.height() + 1, 2 * math.log2(1024 + 1))   # Lemma 13.1: height <= 2 lg(n+1)

    def test_rotation_preserves_inorder(self):
        t = RBTree()
        for k in (4, 2, 6, 1, 3, 5, 7):
            t.insert(k)
        before = t.keys()
        t.left_rotate(t.root)
        self.assertEqual(t.keys(), before)
        t.right_rotate(t.root)
        self.assertEqual(t.keys(), before)

    def test_duplicates(self):
        t = RBTree()
        for k in (3, 3, 3, 1, 3):
            t.insert(k)
            t.check()
        t.delete(t.search(3))
        t.check()
        self.assertEqual(t.keys(), [1, 3, 3, 3])

    def test_random_operations_keep_all_properties(self):
        rng = random.Random(13)
        cases_seen_ins, cases_seen_del = [0, 0, 0], [0, 0, 0, 0]
        for trial in range(30):
            t, ref = RBTree(), []
            for _ in range(rng.randint(0, 300)):
                if ref and rng.random() < 0.45:
                    k = rng.choice(ref)
                    t.delete(t.search(k))
                    ref.remove(k)
                else:
                    k = rng.randint(0, 200)
                    t.insert(k)
                    ref.append(k)
                ref.sort()
                bh = t.check()                                    # all 5 properties after every operation
                self.assertEqual(bh, t.black_height())
                self.assertEqual(t.keys(), ref)
                self.assertEqual(t.size, len(ref))
                if ref:
                    self.assertLessEqual(t.height() + 1, 2 * math.log2(len(ref) + 1))
                    self.assertEqual(t.maximum().key, ref[-1])
            cases_seen_ins = [a + b for a, b in zip(cases_seen_ins, t.stats.insert_cases)]
            cases_seen_del = [a + b for a, b in zip(cases_seen_del, t.stats.delete_cases)]
        self.assertTrue(all(cases_seen_ins) and all(cases_seen_del))     # every fixup case exercised

    def test_order_book(self):
        events = load(Path(__file__).resolve().parents[1] / "data" / "bid_book.csv")
        seen = []
        t, lines = run_book(events, on_step=lambda e, info: seen.append(e))
        self.assertEqual(lines, [
            "Bid levels (low to high): 9.54 9.56 9.59 9.61 9.63 9.68",
            "Best bid: RM9.68 x 80 lots",
            "Levels: 6  Height: 2  Black-height: 2",
            "Rotations: 5  Recolourings: 19",
            "Insert fixup cases 1/2/3: 2/1/1  Delete fixup cases 1/2/3/4: 1/1/1/1"])
        self.assertEqual(t.check(), 2)
        self.assertEqual(seen.count("rotate"), 5)
        self.assertEqual(t.root.key, 961)
        self.assertEqual("".join(n.color for n in t.inorder()), "RBRBBR")


if __name__ == "__main__":
    unittest.main()
