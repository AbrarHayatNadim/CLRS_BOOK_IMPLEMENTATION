import math
import random
import unittest
from pathlib import Path

from b_tree import T, BTree, load


def check_btree(tc, tree, expected_keys):
    t = tree.t
    leaf_depths = set()

    def walk(x, depth, lo, hi):
        if x is not tree.root:
            tc.assertGreaterEqual(x.n, t - 1)              # at least t-1 keys
        tc.assertLessEqual(x.n, 2 * t - 1)                 # at most 2t-1 keys
        tc.assertEqual(x.keys, sorted(x.keys))             # keys sorted within the node
        for k in x.keys:                                   # keys within the range given by the parent
            tc.assertTrue((lo is None or k >= lo) and (hi is None or k <= hi))
        if x.leaf:
            tc.assertEqual(x.c, [])
            leaf_depths.add(depth)
            return
        tc.assertEqual(len(x.c), x.n + 1)                  # internal: n + 1 children
        bounds = [lo] + x.keys + [hi]
        for i, ch in enumerate(x.c):
            walk(ch, depth + 1, bounds[i], bounds[i + 1])

    walk(tree.root, 0, None, None)
    tc.assertEqual(len(leaf_depths), 1)                    # all leaves at the same depth
    tc.assertEqual(leaf_depths.pop(), tree.height())
    tc.assertEqual(tree.inorder(), sorted(expected_keys))
    n = len(expected_keys)
    if n:
        tc.assertGreaterEqual(tree.root.n, 1)
        tc.assertLessEqual(tree.height(), math.log((n + 1) / 2, t) + 1e-9)   # CLRS Theorem 18.1


class BTreeTests(unittest.TestCase):
    def test_edges(self):
        with self.assertRaises(ValueError):
            BTree(1)
        tr = BTree(2)
        self.assertIsNone(tr.search(5))                    # empty tree
        check_btree(self, tr, [])
        tr.insert(5)
        self.assertEqual(tr.search(5)[0].keys, [5])
        for k in (5, 5, 5, 5):                             # duplicates (CLRS allows them)
            tr.insert(k)
        check_btree(self, tr, [5] * 5)

    def test_root_split_grows_height(self):
        tr = BTree(2)
        for k in (1, 2, 3):
            tr.insert(k)
        self.assertEqual((tr.height(), tr.root.keys), (0, [1, 2, 3]))
        tr.insert(4)                                       # full root splits: median 2 moves up
        self.assertEqual((tr.height(), tr.root.keys), (1, [2]))
        self.assertEqual([c.keys for c in tr.root.c], [[1], [3, 4]])
        self.assertEqual(tr.stats.splits, 1)

    def test_random_invariants(self):
        rng = random.Random(44)
        for t in (2, 3, 4):
            for trial in range(40):
                tr, keys = BTree(t), []
                for _ in range(rng.randint(0, 120)):
                    k = rng.randint(0, 200)
                    tr.insert(k)
                    keys.append(k)
                    check_btree(self, tr, keys)            # invariants after every insertion
                present = set(keys)
                for k in range(-1, 202):
                    hit = tr.search(k)
                    self.assertEqual(hit is not None, k in present)
                    if hit:
                        x, i = hit
                        self.assertEqual(x.keys[i], k)
                        self.assertLessEqual(tr.last_visits, tr.height() + 1)

    def test_sorted_input(self):
        for t in (2, 3):
            tr = BTree(t)
            for k in range(300):
                tr.insert(k)
            check_btree(self, tr, list(range(300)))

    def test_accounts(self):
        rows = load(Path(__file__).resolve().parents[1] / "data" / "accounts.csv")
        tr = BTree(T)
        keys = [a for op, a, _ in rows if op == "insert"]
        for k in keys:
            tr.insert(k)
        check_btree(self, tr, keys)
        self.assertEqual([[x.keys for x in lvl] for lvl in tr.nodes_by_level()],
                         [[[5021]], [[3170], [6410, 8840]],
                          [[1265, 2733], [3871, 4588], [5590], [6999, 7305], [9902]]])
        self.assertEqual((tr.stats.splits, tr.stats.disk_reads, tr.stats.disk_writes), (5, 12, 28))
        self.assertIsNotNone(tr.search(5590))
        self.assertEqual(tr.last_visits, 3)
        self.assertIsNone(tr.search(4000))
        self.assertEqual(tr.last_visits, 3)


if __name__ == "__main__":
    unittest.main()
