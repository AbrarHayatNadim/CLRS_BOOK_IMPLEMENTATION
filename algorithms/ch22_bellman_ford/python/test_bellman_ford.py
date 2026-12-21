import itertools
import random
import unittest
from decimal import Decimal
from pathlib import Path

from bellman_ford import (INF, bellman_ford, cycle_weight, find_negative_cycle, fmt, load, loop_product,
                          weight)


def floyd_warshall(n, edges):
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        D[u][v] = min(D[u][v], w)
    for k, i, j in itertools.product(range(n), repeat=3):
        if D[i][k] + D[k][j] < D[i][j]:
            D[i][j] = D[i][k] + D[k][j]
    return D


def random_graph(rng, n, m, lo, hi):
    return [(rng.randrange(n), rng.randrange(n), rng.randint(lo, hi)) for _ in range(m)]


class BellmanFordTests(unittest.TestCase):
    def test_single_vertex_and_unreachable(self):
        self.assertEqual(bellman_ford(1, [], 0)[:2], (True, [0]))
        ok, d, pi = bellman_ford(4, [(0, 1, 5), (2, 3, -7)], 0)
        self.assertTrue(ok)
        self.assertEqual(d, [0, 5, INF, INF])
        self.assertEqual(pi, [None, 0, None, None])

    def test_unreachable_negative_cycle_is_ignored(self):
        ok, d, _ = bellman_ford(4, [(0, 1, 2), (2, 3, -5), (3, 2, 1)], 0)
        self.assertTrue(ok)
        self.assertEqual(d[:2], [0, 2])

    def test_negative_edges_no_cycle(self):
        ok, d, pi = bellman_ford(4, [(0, 1, 4), (0, 2, 5), (2, 1, -3), (1, 3, 2)], 0)
        self.assertTrue(ok)
        self.assertEqual(d, [0, 2, 5, 4])
        self.assertEqual(pi, [None, 2, 0, 1])

    def test_random_against_floyd_warshall(self):
        rng = random.Random(22)
        for trial in range(400):
            n = rng.randint(1, 7)
            edges = random_graph(rng, n, rng.randint(0, 14), -4, 9)
            s = rng.randrange(n)
            D = floyd_warshall(n, edges)
            neg_reachable = any(D[s][v] < INF and D[v][v] < 0 for v in range(n))
            ok, d, pi = bellman_ford(n, edges, s)
            self.assertEqual(ok, not neg_reachable, f"trial {trial}")
            if ok:
                self.assertEqual(d, D[s])
                for v in range(n):              # pi edges are tight shortest-path edges
                    if pi[v] is not None:
                        self.assertEqual(d[v], d[pi[v]] + min(w for a, b, w in edges if (a, b) == (pi[v], v)))
            else:
                cyc = find_negative_cycle(n, edges, d, pi)
                self.assertIsNotNone(cyc)
                self.assertEqual(len(set(cyc)), len(cyc))
                self.assertLess(cycle_weight(edges, cyc), 0)

    def test_weights_and_format(self):
        self.assertEqual(weight("1"), 0)
        self.assertEqual(weight("0.2240"), 1496109)
        self.assertEqual(fmt(-1205971), "-1.2060")
        self.assertEqual(fmt(50), "0.0001")
        self.assertEqual(fmt(-49), "0.0000")

    def test_fx_quotes(self):
        m = load(Path(__file__).resolve().parents[1] / "data" / "fx_quotes.csv")
        self.assertEqual(m.names, ["MYR", "USD", "SGD", "EUR", "GBP", "JPY"])
        self.assertEqual([w for *_, w in m.edges], [1496109, -1492904, 1208985, -1205971, -292670, 83382,
                                                    -1574846, 156654, -1731656, -4718499, 3519981])
        ok, d, pi = bellman_ford(len(m.names), m.edges, 0)
        self.assertFalse(ok)
        cyc = find_negative_cycle(len(m.names), m.edges, d, pi)
        self.assertEqual([m.names[v] for v in cyc], ["MYR", "USD", "SGD"])
        self.assertEqual(cycle_weight(m.edges, cyc), -2532)
        self.assertEqual(loop_product(m, cyc), Decimal("1.0025344"))

    def test_fx_without_arbitrage(self):
        m = load(Path(__file__).resolve().parents[1] / "data" / "fx_quotes.csv")
        edges = [(u, v, w) for u, v, w in m.edges if (m.names[u], m.names[v]) != ("SGD", "MYR")]
        ok, d, _ = bellman_ford(len(m.names), edges, 0)
        self.assertTrue(ok)
        self.assertEqual(d, floyd_warshall(len(m.names), edges)[0])


if __name__ == "__main__":
    unittest.main()
