import random
import unittest
from pathlib import Path

from rooted_trees import LCRSTree, TreeNode, load


def check_invariants(tc, t):
    """Every child's p is its parent; sibling chains share a parent; every node reached exactly once."""
    seen = set()
    for key in [t.root.key] + [y.key for y in t.descendants(t.root)]:
        tc.assertNotIn(key, seen)
        seen.add(key)
        x = t.nodes[key]
        for c in t.children(x):
            tc.assertIs(c.p, x)
    tc.assertEqual(seen, set(t.nodes))
    tc.assertIsNone(t.root.p)
    tc.assertIsNone(t.root.right_sibling)


def random_tree(rng, n):
    """Build an LCRS tree and a reference dict of child lists with the same shape."""
    t, ref = LCRSTree(), {0: []}
    t.make_root(TreeNode(0))
    for k in range(1, n):
        par = rng.randrange(k)
        t.add_child(t.nodes[par], TreeNode(k))
        ref[par].insert(0, k)                 # add_child prepends
        ref[k] = []
    return t, ref


def ref_preorder(ref, v):
    out = [v]
    for c in ref[v]:
        out += ref_preorder(ref, c)
    return out


class RootedTreeTests(unittest.TestCase):
    def test_single_node(self):
        t = LCRSTree()
        t.make_root(TreeNode("CEO"))
        self.assertEqual(t.preorder(), ["CEO"])
        self.assertEqual(t.headcount("CEO"), 0)
        self.assertEqual(t.depth(), 1)
        self.assertEqual(t.chain_to_root("CEO"), ["CEO"])
        with self.assertRaises(ValueError):
            t.make_root(TreeNode("X"))
        with self.assertRaises(ValueError):
            t.detach(t.root)

    def test_errors(self):
        t = LCRSTree()
        a, b, c = TreeNode("a"), TreeNode("b"), TreeNode("c")
        t.make_root(a); t.add_child(a, b); t.add_child(b, c)
        with self.assertRaises(ValueError):
            t.add_child(a, c)                     # c already placed
        with self.assertRaises(ValueError):
            t.move("b", "c")                      # under own descendant

    def test_random_against_child_lists(self):
        rng = random.Random(10)
        for n in (2, 5, 30, 400):
            t, ref = random_tree(rng, n)
            self.assertEqual(t.preorder(), ref_preorder(ref, 0))
            for v in rng.sample(range(n), min(n, 10)):
                self.assertEqual([c.key for c in t.children(t.nodes[v])], ref[v])
                self.assertEqual(t.headcount(v), len(ref_preorder(ref, v)) - 1)
            check_invariants(self, t)

    def test_random_moves(self):
        rng = random.Random(12)
        t, _ = random_tree(rng, 60)
        for _ in range(200):
            x, m = rng.randrange(1, 60), rng.randrange(60)
            anc, y = False, t.nodes[m]
            while y is not None:
                anc |= y is t.nodes[x]
                y = y.p
            if anc:
                with self.assertRaises(ValueError):
                    t.move(x, m)
            else:
                t.move(x, m)
                self.assertIs(t.nodes[x].p, t.nodes[m])
                self.assertIs(t.nodes[m].left_child, t.nodes[x])
            check_invariants(self, t)

    def test_deep_chain_no_recursion_limit(self):
        t = LCRSTree()
        t.make_root(TreeNode(0))
        for k in range(1, 5000):
            t.add_child(t.nodes[k - 1], TreeNode(k))
        self.assertEqual(t.depth(), 5000)
        self.assertEqual(t.headcount(0), 4999)

    def test_org_chart(self):
        t = load(Path(__file__).resolve().parents[1] / "data" / "org_chart.csv")
        self.assertEqual(t.preorder(), ["CEO", "CFO", "FC", "AP", "TRS", "CTO", "ENG", "BE", "FE", "DATA", "COO", "OPS"])
        self.assertEqual([t.headcount(k) for k in ("CFO", "CTO", "COO")], [3, 4, 1])
        self.assertEqual(t.chain_to_root("FE"), ["FE", "ENG", "CTO", "CEO"])
        self.assertEqual(t.depth(), 4)
        t.move("TRS", "COO")
        self.assertEqual([t.headcount(k) for k in ("CFO", "CTO", "COO")], [2, 4, 2])
        self.assertEqual([c.key for c in t.children(t.nodes["COO"])], ["TRS", "OPS"])
        check_invariants(self, t)


if __name__ == "__main__":
    unittest.main()
