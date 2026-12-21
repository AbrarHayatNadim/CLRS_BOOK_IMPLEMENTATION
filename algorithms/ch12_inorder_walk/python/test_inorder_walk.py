import random
import unittest
from pathlib import Path

from inorder_walk import (Node, build, height, inorder_iterative, inorder_tree_walk, load, postorder, preorder,
                          report, subtree_total)


def walk(root):
    out = []
    inorder_tree_walk(root, lambda n: out.append(n.key))
    return out


class InorderWalkTests(unittest.TestCase):
    def test_empty_and_single(self):
        self.assertEqual(walk(None), [])
        self.assertEqual(walk(build([(7, 1)])), [7])
        self.assertEqual(subtree_total(None), 0)

    def test_degenerate_path(self):
        root = build([(k, 0) for k in range(10)])      # sorted arrivals: a right-going path
        self.assertEqual(height(root), 9)
        self.assertEqual(walk(root), list(range(10)))

    def test_duplicates(self):
        self.assertEqual(walk(build([(3, 0), (1, 0), (3, 0), (1, 0)])), [1, 1, 3, 3])

    def test_random_sorted_and_linear(self):
        rng = random.Random(29)
        for n in range(80):
            keys = [rng.randint(0, 99) for _ in range(n)]
            root = build([(k, k) for k in keys])
            self.assertEqual(walk(root), sorted(keys))                      # Theorem 12.1: sorted output
            self.assertEqual([x.key for x in inorder_iterative(root)], sorted(keys))
            events = []
            inorder_tree_walk(root, lambda x: None, on_step=lambda e, x, d: events.append(e))
            self.assertEqual(events.count("enter"), n)                     # each node entered once: Θ(n)
            self.assertEqual(events.count("visit"), n)
            pre, post = preorder(root, []), postorder(root, [])
            self.assertEqual(sorted(x.key for x in pre), sorted(keys))
            if n:
                self.assertIs(pre[0], root)
                self.assertIs(post[-1], root)
                self.assertEqual(subtree_total(root), sum(keys))
                rebuilt = build([(x.key, 0) for x in pre])              # preorder re-insert keeps the shape
                self.assertEqual([x.key for x in preorder(rebuilt, [])], [x.key for x in pre])

    def test_report(self):
        rows = load(Path(__file__).resolve().parents[1] / "data" / "accounts.csv")
        self.assertEqual(report(rows), [
            "Report: 1988 RM12500, 2675 RM830, 3104 RM45200, 4450 RM7600, 5021 RM21050, 6032 RM3300, "
            "7710 RM98000, 8890 RM15420",
            "Accounts: 8  Total: RM203900  Height: 3",
            "Preorder (backup): 5021 3104 1988 2675 4450 7710 6032 8890",
            "Postorder: 2675 1988 4450 3104 6032 8890 7710 5021",
            "Left subtree total: RM66130  Right subtree total: RM116720"])


if __name__ == "__main__":
    unittest.main()
