import itertools
import random
import unittest
from pathlib import Path

from difference_constraints import INF, bellman_ford, constraint_graph, load, solve


def satisfies(x, cons):
    return all(x[j] - x[i] <= b for j, i, b in cons)


def has_negative_cycle(n, edges):
    """Floyd-Warshall reference: a negative cycle exists iff some D[v][v] < 0."""
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        D[u][v] = min(D[u][v], w)
    for k, i, j in itertools.product(range(n), repeat=3):
        if D[i][k] + D[k][j] < D[i][j]:
            D[i][j] = D[i][k] + D[k][j]
    return any(D[v][v] < 0 for v in range(n))


def random_system(rng, n, m, lo, hi):
    cons = []
    for _ in range(m):
        j, i = rng.sample(range(1, n + 1), 2) if n > 1 else (1, 1)
        cons.append((j, i, rng.randint(lo, hi)))
    return cons


class DifferenceConstraintsTests(unittest.TestCase):
    def test_trivial_systems(self):
        self.assertEqual(solve(0, []), (True, [0], None))
        self.assertEqual(solve(1, []), (True, [0, 0], None))
        ok, x, _ = solve(2, [(2, 1, -5)])                  # x2 - x1 <= -5
        self.assertTrue(ok)
        self.assertEqual(x[1:], [0, -5])

    def test_clrs_style_example(self):
        # x1 - x2 <= 0, x1 - x5 <= -1, x2 - x5 <= 1, x3 - x1 <= 5, x4 - x1 <= 4,
        # x4 - x3 <= -1, x5 - x3 <= -3, x5 - x4 <= -3   (an 8-constraint system like CLRS's example)
        cons = [(1, 2, 0), (1, 5, -1), (2, 5, 1), (3, 1, 5), (4, 1, 4), (4, 3, -1), (5, 3, -3), (5, 4, -3)]
        ok, x, _ = solve(5, cons)
        self.assertTrue(ok)
        self.assertEqual(x[1:], [-5, -3, 0, -1, -4])
        self.assertTrue(satisfies(x, cons))

    def test_infeasible_cycle(self):
        cons = [(2, 1, 3), (3, 2, -2), (1, 3, -2)]         # going round: 3 - 2 - 2 = -1 < 0
        ok, x, cyc = solve(3, cons)
        self.assertFalse(ok)
        self.assertIsNone(x)
        self.assertEqual(sorted(cyc), [1, 2, 3])

    def test_random_against_brute_force(self):
        rng = random.Random(22)
        for trial in range(250):
            n = rng.randint(1, 3)
            cons = random_system(rng, n, rng.randint(0, 6), -5, 5)
            ok, x, cyc = solve(n, cons)
            box = range(-5 * n, 1)                          # if feasible, a solution exists in this box
            sols = [(0,) + t for t in itertools.product(box, repeat=n) if satisfies((0,) + t, cons)]
            self.assertEqual(ok, bool(sols), f"trial {trial}")
            if ok:
                self.assertTrue(satisfies(x, cons))
                self.assertTrue(all(v <= 0 for v in x))
                self.assertEqual(sum(x), max(sum(t) for t in sols))   # x maximises the sum subject to x <= 0
            else:
                self.assertIsNotNone(cyc)

    def test_random_larger_against_floyd_warshall(self):
        rng = random.Random(56)
        for trial in range(200):
            n = rng.randint(2, 7)
            cons = random_system(rng, n, rng.randint(0, 14), -6, 9)
            ok, x, cyc = solve(n, cons)
            g_n, edges = constraint_graph(n, cons)
            self.assertEqual(ok, not has_negative_cycle(g_n, edges), f"trial {trial}")
            if ok:
                self.assertTrue(satisfies(x, cons))
                shifted = [v + 100 for v in x]              # adding a constant keeps it a solution
                self.assertTrue(satisfies(shifted, cons))
            else:
                w = {(u, v): min(c for a, b2, c in edges if (a, b2) == (u, v)) for u, v, _ in edges}
                self.assertLess(sum(w[(a, b2)] for a, b2 in zip(cyc, cyc[1:] + cyc[:1])), 0)

    def test_batch(self):
        b = load(Path(__file__).resolve().parents[1] / "data" / "batch_constraints.csv")
        self.assertEqual(b.jobs, ["v0", "L", "I", "R", "G", "B"])
        ok, x, _ = solve(5, b.cons)
        self.assertTrue(ok)
        self.assertEqual(x[1:], [-90, -60, -40, 0, -50])
        self.assertTrue(satisfies(x, b.cons))
        tighter = b.cons + [(4, 1, 80)]                    # report within 80 min of ledger close: impossible
        self.assertFalse(solve(5, tighter)[0])

    def test_unreachable_from_other_source(self):
        ok, d, _ = bellman_ford(3, [(0, 1, 2)], 0)          # plain Bellman-Ford leaves unreachable vertices at inf
        self.assertTrue(ok)
        self.assertEqual(d, [0, 2, INF])


if __name__ == "__main__":
    unittest.main()
