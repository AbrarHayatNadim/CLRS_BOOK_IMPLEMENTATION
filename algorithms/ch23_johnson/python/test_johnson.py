import random
import unittest
from pathlib import Path

from johnson import INF, NegativeCycleError, Graph, bellman_ford, johnson, load, report, route


def floyd_warshall(n, edges):
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        D[u][v] = min(D[u][v], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if D[i][k] < INF and D[k][j] < INF and D[i][k] + D[k][j] < D[i][j]:
                    D[i][j] = D[i][k] + D[k][j]
    return D


def random_graph(rng, n, p, shifted):
    """Random digraph. shifted=True gives weights w + h(u) - h(v) with w >= 0: some are negative, but every
    cycle keeps its non-negative weight, so there is no negative cycle."""
    h = [rng.randint(0, 12) for _ in range(n)]
    edges = []
    for u in range(n):
        for v in range(n):
            if u != v and rng.random() < p:
                w = rng.randint(0, 15)
                edges.append((u, v, w + h[u] - h[v] if shifted else w))
    return edges


class JohnsonTests(unittest.TestCase):
    def test_tiny(self):
        D, _, h, _ = johnson(1, [])
        self.assertEqual((D, h), ([[0]], [0]))
        D, Pi, _, _ = johnson(2, [(0, 1, -5)])
        self.assertEqual(D, [[0, -5], [INF, 0]])
        self.assertEqual(route(Pi, 0, 1), [0, 1])
        self.assertIsNone(route(Pi, 1, 0))

    def test_random_against_floyd_warshall_and_bellman_ford(self):
        rng = random.Random(23)
        for trial in range(150):
            n = rng.randint(1, 8)
            edges = random_graph(rng, n, rng.choice([0.2, 0.4, 0.7]), trial % 3 != 0)
            D, Pi, h, rew = johnson(n, edges)
            self.assertEqual(D, floyd_warshall(n, edges))
            for s in range(n):
                self.assertEqual(D[s], bellman_ford(n, edges, s))
            self.assertTrue(all(w2 >= 0 for _, _, _, w2 in rew))          # reweighting removes negative edges
            self.assertTrue(all(x <= 0 for x in h))                        # h(v) <= w(s, v) = 0
            W = {}
            for u, v, w in edges:
                W[(u, v)] = min(W.get((u, v), INF), w)
            for s in range(n):
                for t in range(n):
                    p = route(Pi, s, t)
                    if D[s][t] >= INF:
                        self.assertIsNone(p)
                    else:
                        self.assertEqual(sum(W[(a, b)] for a, b in zip(p, p[1:])), D[s][t])

    def test_path_weights_shift_by_potentials(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "freight_lanes.csv")
        _, _, h, rew = johnson(len(g.names), g.edges)
        w = {(u, v): x for u, v, x, _ in rew}
        w2 = {(u, v): y for u, v, _, y in rew}
        p = [3, 2, 1, 4, 2]                         # JB -> KL -> IPH -> KTN -> KL, any path
        self.assertEqual(sum(w2[e] for e in zip(p, p[1:])), sum(w[e] for e in zip(p, p[1:])) + h[p[0]] - h[p[-1]])

    def test_negative_cycle(self):
        with self.assertRaises(NegativeCycleError):
            johnson(3, [(0, 1, 2), (1, 2, -4), (2, 1, 1)])
        rng = random.Random(4)
        for _ in range(60):
            n = rng.randint(2, 7)
            edges = random_graph(rng, n, 0.4, False)
            a, b = rng.sample(range(n), 2)
            edges += [(a, b, -rng.randint(6, 9)), (b, a, rng.randint(1, 5))]
            with self.assertRaises(NegativeCycleError):
                johnson(n, edges)

    def test_freight(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "freight_lanes.csv")
        self.assertEqual(g.names, ["PEN", "IPH", "KL", "JB", "KTN"])
        D, Pi, h, _ = johnson(5, g.edges)
        self.assertEqual(h, [0, -4, -3, 0, 0])
        self.assertEqual(D, [[0, 4, 7, 13, 11], [INF, 0, 3, 9, 7], [INF, -1, 0, 6, 6],
                             [INF, -4, -3, 0, 3], [INF, -3, -2, 4, 0]])
        self.assertEqual(report(g)[-1], "Best rebate route: JB -> KL -> IPH (-4)")


if __name__ == "__main__":
    unittest.main()
