import random
import unittest
from pathlib import Path

from matrix_chain import (Counter, chain_multiply, dims, left_to_right_cost, load, matrix_chain_order, multiply,
                          optimal_parens)


def all_parenthesisations(i, j):
    """Every full parenthesisation of matrices i..j as (string, split tree)."""
    if i == j:
        return [(f"A{i + 1}", i)]
    out = []
    for k in range(i, j):
        for ls, lt in all_parenthesisations(i, k):
            for rs, rt in all_parenthesisations(k + 1, j):
                out.append((f"({ls}{rs})", (lt, rt, i, k, j)))
    return out


def tree_cost(t, p):
    if isinstance(t, int):
        return 0
    lt, rt, i, k, j = t
    return tree_cost(lt, p) + tree_cost(rt, p) + p[i] * p[k + 1] * p[j + 1]


class MatrixChainTests(unittest.TestCase):
    def test_edges(self):
        m, s = matrix_chain_order([4, 7])                       # one matrix: nothing to multiply
        self.assertEqual((m, optimal_parens(s, 0, 0)), ([[0]], "A1"))
        m, s = matrix_chain_order([2, 3, 4])                    # two matrices: one way
        self.assertEqual((m[0][1], optimal_parens(s, 0, 1)), (24, "(A1A2)"))

    def test_against_brute_force(self):
        rng = random.Random(14)
        for _ in range(150):
            n = rng.randint(1, 7)
            p = [rng.randint(1, 30) for _ in range(n + 1)]
            m, s = matrix_chain_order(p)
            options = all_parenthesisations(0, n - 1)
            best = min(tree_cost(t, p) for _, t in options)
            self.assertEqual(m[0][n - 1], best)
            cost = {text: tree_cost(t, p) for text, t in options}
            self.assertEqual(cost[optimal_parens(s, 0, n - 1)], best)   # the printed order achieves it
            self.assertLessEqual(best, left_to_right_cost(p))

    def test_catalan_count_and_checks(self):
        self.assertEqual([len(all_parenthesisations(0, n - 1)) for n in range(1, 8)], [1, 1, 2, 5, 14, 42, 132])
        for n in range(1, 9):
            c = Counter(); matrix_chain_order([2] * (n + 1), c)
            self.assertEqual(c.checks, (n ** 3 - n) // 6)

    def test_real_product_matches_cost(self):
        rng = random.Random(5)
        p = [3, 5, 2, 6, 4]
        mats = [[[rng.randint(-3, 3) for _ in range(p[t + 1])] for _ in range(p[t])] for t in range(len(p) - 1)]
        m, s = matrix_chain_order(p)
        cnt = [0]
        fast = chain_multiply(mats, s, 0, 3, cnt)
        slow = mats[0]
        for t in range(1, 4):
            slow = multiply(slow, mats[t])
        self.assertEqual(fast, slow)                                       # same product, any order
        self.assertEqual(cnt[0], m[0][3])                                  # and exactly m[1, n] scalar products

    def test_pipeline(self):
        stages = load(Path(__file__).resolve().parents[1] / "data" / "scoring_pipeline.csv")
        p = dims(stages)
        c = Counter()
        m, s = matrix_chain_order(p, c)
        self.assertEqual(p, [50, 10, 40, 30, 5, 60, 20])
        self.assertEqual(m[0][5], 21500)
        self.assertEqual(optimal_parens(s, 0, 5), "((A1(A2(A3A4)))(A5A6))")
        self.assertEqual(left_to_right_cost(p), 162500)
        self.assertEqual(c.checks, 35)


if __name__ == "__main__":
    unittest.main()
