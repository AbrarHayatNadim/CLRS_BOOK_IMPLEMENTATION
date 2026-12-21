import random
import unittest
from pathlib import Path

from bst import BST, load, run_desk


def check_bst(tc, t):
    """BST property and parent pointers hold at every node."""
    def rec(x, lo, hi):
        if x is None:
            return 0
        if lo is not None:
            tc.assertGreaterEqual(x.key, lo)
        if hi is not None:
            tc.assertLessEqual(x.key, hi)
        for c in (x.left, x.right):
            if c is not None:
                tc.assertIs(c.p, x)
        return 1 + rec(x.left, lo, x.key) + rec(x.right, x.key, hi)
    if t.root is not None:
        tc.assertIsNone(t.root.p)
    return rec(t.root, None, None)


class BSTTests(unittest.TestCase):
    def test_empty_and_single(self):
        t = BST()
        self.assertIsNone(t.search(5))
        self.assertIsNone(t.minimum())
        self.assertEqual(t.height(), -1)
        n = t.insert(5)
        self.assertIs(t.search(5), n)
        self.assertIsNone(t.successor(n))
        t.delete(n)
        self.assertIsNone(t.root)

    def test_three_delete_cases(self):
        for victim in (1, 4, 6, 3, 5):        # leaf, one child, two children (successor child / deeper)
            t = BST()
            for k in (5, 3, 8, 1, 4, 6, 9, 7):
                t.insert(k)
            t.delete(t.search(victim))
            self.assertEqual(t.keys(), sorted({5, 3, 8, 1, 4, 6, 9, 7} - {victim}))
            check_bst(self, t)

    def test_duplicates(self):
        t = BST()
        for k in (2, 2, 1, 2):
            t.insert(k)
        self.assertEqual(t.keys(), [1, 2, 2, 2])
        check_bst(self, t)

    def test_random_against_sorted_list(self):
        rng = random.Random(12)
        for trial in range(40):
            t, ref = BST(), []
            for _ in range(rng.randint(0, 60)):
                if ref and rng.random() < 0.4:
                    k = rng.choice(ref)
                    t.delete(t.search(k))
                    ref.remove(k)
                else:
                    k = rng.randint(0, 50)
                    t.insert(k)
                    ref.append(k)
                ref.sort()
                self.assertEqual(check_bst(self, t), len(ref))          # invariant after every operation
                self.assertEqual(t.keys(), ref)
            if ref:
                self.assertEqual(t.minimum().key, ref[0])
                self.assertEqual(t.maximum().key, ref[-1])
                nodes = list(t.inorder())
                for a, b in zip(nodes, nodes[1:]):
                    self.assertIs(t.successor(a), b)
                    self.assertIs(t.predecessor(b), a)
                self.assertIsNone(t.successor(nodes[-1]))
            for k in range(-1, 52):
                self.assertEqual(t.search(k) is not None, k in ref)

    def test_fx_desk(self):
        rows = load(Path(__file__).resolve().parents[1] / "data" / "fx_rates.csv")
        self.assertEqual(run_desk(rows), [
            "Board (in order): AUD CNY EUR GBP IDR JPY KRW SGD THB USD",
            "Height: 4",
            "Search IDR: 0.0003 MYR (5 comparisons)",
            "Search CHF: not quoted (4 comparisons)",
            "First: AUD  Last: USD",
            "Successor of EUR: GBP",
            "Successor of JPY: KRW",
            "After removing JPY and KRW: AUD CNY EUR GBP IDR SGD THB USD  Height: 3  Root: SGD"])


if __name__ == "__main__":
    unittest.main()
