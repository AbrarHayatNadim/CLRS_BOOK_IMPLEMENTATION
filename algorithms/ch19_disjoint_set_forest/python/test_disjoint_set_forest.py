import random
import unittest
from pathlib import Path

from disjoint_set_forest import DisjointSetForest, load, resolve


def brute_labels(n, pairs):
    """Component label of every element by repeated relabelling (no union-find)."""
    label = list(range(n))
    changed = True
    while changed:
        changed = False
        for a, b in pairs:
            m = min(label[a], label[b])
            if label[a] != m or label[b] != m:
                label[a] = label[b] = m
                changed = True
    return label


class DisjointSetForestTests(unittest.TestCase):
    def check_forest(self, ds):
        size = {}
        for x in ds.p:
            r = x
            while ds.p[r] != r:
                r = ds.p[r]
            size[r] = size.get(r, 0) + 1
            if ds.p[x] != x:
                self.assertLess(ds.rank[x], ds.rank[ds.p[x]])        # ranks strictly increase toward the root
        for r, sz in size.items():
            self.assertLessEqual(2 ** ds.rank[r], sz)                # a root of rank k has >= 2^k nodes

    def test_edges(self):
        ds = DisjointSetForest()
        ds.make_set("a")
        self.assertEqual(ds.find_set("a"), "a")
        with self.assertRaises(ValueError):
            ds.make_set("a")
        with self.assertRaises(KeyError):
            ds.find_set("zz")
        ds.make_set("b")
        self.assertTrue(ds.union("a", "b"))
        self.assertFalse(ds.union("b", "a"))                          # already together
        self.assertEqual(ds.rank[ds.find_set("a")], 1)
        self.assertEqual(ds.groups(), [["a", "b"]])

    def test_union_by_rank_and_compression(self):
        ds = DisjointSetForest()
        for x in range(4):
            ds.make_set(x)
        ds.union(0, 1); ds.union(2, 3); ds.union(1, 3)               # two rank-1 trees -> rank 2
        root = [x for x in range(4) if ds.p[x] == x][0]               # look without compressing
        self.assertEqual((root, ds.rank[root]), (3, 2))
        deep = [x for x in range(4) if ds.p[x] != root and ds.p[x] != x]
        self.assertEqual(deep, [0])                                   # exactly one node at depth 2
        self.assertEqual(ds.find_set(0), 3)
        self.assertEqual(ds.compressed, 1)
        self.assertEqual(ds.p[deep[0]], root)                         # compressed straight to the root

    def test_random_against_brute_force(self):
        rng = random.Random(45)
        for trial in range(150):
            n = rng.randint(1, 40)
            ds = DisjointSetForest()
            for x in range(n):
                ds.make_set(x)
            pairs = []
            for _ in range(rng.randint(0, 2 * n)):
                a, b = rng.randrange(n), rng.randrange(n)
                ds.union(a, b)
                pairs.append((a, b))
                self.check_forest(ds)                                 # invariants after every operation
                label = brute_labels(n, pairs)
                for _ in range(5):
                    x, y = rng.randrange(n), rng.randrange(n)
                    self.assertEqual(ds.find_set(x) == ds.find_set(y), label[x] == label[y])
                    path_root = ds.find_set(x)
                    self.assertEqual(ds.p[x], path_root)              # after FIND-SET, x points at its root
            self.assertEqual(len(ds.groups()), len(set(brute_labels(n, pairs))))
            self.assertLessEqual(max(ds.rank.values()), n.bit_length() - 1)   # rank <= floor(lg n)

    def test_customer_records(self):
        recs = load(Path(__file__).resolve().parents[1] / "data" / "customer_records.csv")
        ds, unions = resolve(recs)
        self.assertEqual(len(unions), 6)
        self.assertEqual((ds.links, ds.compressed, max(ds.rank.values())), (6, 1, 2))
        self.assertEqual(ds.groups(), [["R1", "R2", "R3", "R4", "R5", "R7"], ["R6", "R8"], ["R9"]])


if __name__ == "__main__":
    unittest.main()
