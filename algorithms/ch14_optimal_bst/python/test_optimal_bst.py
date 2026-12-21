import random
import unittest
from pathlib import Path

from optimal_bst import (Counter, construct_optimal_bst, load, middle_tree, optimal_bst, per_lookup, show, tree_cost)


def all_bsts(i, j):
    """Every BST on keys k_i..k_j, with dummy leaves (an empty range i..i-1 is the dummy d_{i-1})."""
    if j < i:
        return [j]
    out = []
    for r in range(i, j + 1):
        for left in all_bsts(i, r - 1):
            for right in all_bsts(r + 1, j):
                out.append((r, left, right))
    return out


def inorder_keys(t):
    if isinstance(t, int):
        return []
    r, left, right = t
    return inorder_keys(left) + [r] + inorder_keys(right)


class OptimalBSTTests(unittest.TestCase):
    def test_edges(self):
        e, w, root = optimal_bst([], [7])                    # no keys: every search misses at d0
        self.assertEqual(e[1][0], 7)
        e, w, root = optimal_bst([5], [2, 3])                # one key: root k1, both dummies at depth 1
        self.assertEqual((e[1][1], root[1][1]), (5 + 2 * 2 + 2 * 3, 1))

    def test_clrs_figure(self):
        # The book's example (Figure 14.9) scaled by 100: expected cost 2.75 with k2 at the root.
        e, w, root = optimal_bst([15, 10, 5, 10, 20], [5, 10, 5, 5, 5, 10])
        self.assertEqual((e[1][5], w[1][5], root[1][5]), (275, 100, 2))

    def test_against_all_bsts(self):
        rng = random.Random(14)
        for _ in range(120):
            n = rng.randint(1, 7)
            p = [rng.randint(0, 20) for _ in range(n)]
            q = [rng.randint(0, 20) for _ in range(n + 1)]
            e, w, root = optimal_bst(p, q)
            for i in range(1, n + 1):                         # every subproblem is optimal, not just the top one
                for j in range(i, min(n, i + 3) + 1):
                    sub_p = [0] * (i - 1) + p[i - 1:j] + [0] * (n - j)
                    best = min(tree_cost(t, sub_p, [0] * (n + 1)) +
                               sum((self.depths(t)[d] + 1) * q[d] for d in range(i - 1, j + 1))
                               for t in all_bsts(i, j))
                    self.assertEqual(e[i][j], best)
            tree = construct_optimal_bst(root, 1, n)
            self.assertEqual(inorder_keys(tree), list(range(1, n + 1)))          # it is a BST on all keys
            self.assertEqual(tree_cost(tree, p, q), e[1][n])                     # its cost is e[1, n]
            self.assertEqual(min(tree_cost(t, p, q) for t in all_bsts(1, n)), e[1][n])
            self.assertEqual(w[1][n], sum(p) + sum(q))

    @staticmethod
    def depths(t, depth=0, out=None):
        """Depth of each dummy leaf, keyed by its index."""
        out = {} if out is None else out
        if isinstance(t, int):
            out[t] = depth
        else:
            OptimalBSTTests.depths(t[1], depth + 1, out)
            OptimalBSTTests.depths(t[2], depth + 1, out)
        return out

    def test_counts(self):
        self.assertEqual([len(all_bsts(1, n)) for n in range(0, 7)], [1, 1, 2, 5, 14, 42, 132])   # Catalan numbers
        for n in range(1, 9):
            c = Counter(); optimal_bst([1] * n, [1] * (n + 1), c)
            self.assertEqual(c.checks, n * (n + 1) * (n + 2) // 6)

    def test_spellcheck(self):
        d = load(Path(__file__).resolve().parents[1] / "data" / "spellcheck_lookups.csv")
        c = Counter()
        e, w, root = optimal_bst(d.p, d.q, c)
        tree = construct_optimal_bst(root, 1, 5)
        self.assertEqual((e[1][5], w[1][5]), (253, 100))
        self.assertEqual(show(tree, d.words), "card(bank, loan(fee, rate))")
        self.assertEqual(tree_cost(middle_tree(1, 5), d.p, d.q), 284)
        self.assertEqual((per_lookup(253, 100), per_lookup(1, 3), c.checks), ("2.53", "0.33", 35))


if __name__ == "__main__":
    unittest.main()
