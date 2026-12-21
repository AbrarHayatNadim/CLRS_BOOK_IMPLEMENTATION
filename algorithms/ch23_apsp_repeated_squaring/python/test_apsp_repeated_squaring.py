import random
import unittest
from pathlib import Path

from apsp_repeated_squaring import (INF, Graph, Stats, extend_shortest_paths, faster_apsp, load, slow_apsp)


def bellman_ford_all(n, edges):
    """Reference: run Bellman-Ford from every source."""
    out = []
    for s in range(n):
        d = [INF] * n
        d[s] = 0
        for _ in range(n - 1):
            for u, v, w in edges:
                if d[u] < INF and d[u] + w < d[v]:
                    d[v] = d[u] + w
        out.append(d)
    return out


def random_graph(rng, n, p, negative):
    """Random digraph; with negative=True weights are w + h(u) - h(v) >= ... so no negative cycle exists."""
    h = [rng.randint(0, 10) for _ in range(n)]
    edges = []
    for u in range(n):
        for v in range(n):
            if u != v and rng.random() < p:
                w = rng.randint(1, 20)
                edges.append((u, v, w + h[u] - h[v] if negative else w))
    return Graph([str(i) for i in range(n)], edges)


class RepeatedSquaringTests(unittest.TestCase):
    def test_tiny(self):
        g = Graph(["A"], [])
        self.assertEqual(faster_apsp(g.weight_matrix()), [[0]])
        self.assertEqual(slow_apsp(g.weight_matrix()), [[0]])
        g = Graph(["A", "B"], [(0, 1, 7)])
        self.assertEqual(faster_apsp(g.weight_matrix()), [[0, 7], [INF, 0]])

    def test_parallel_edges_keep_cheapest(self):
        g = Graph(["A", "B"], [(0, 1, 9), (0, 1, 4)])
        self.assertEqual(slow_apsp(g.weight_matrix())[0][1], 4)

    def test_extend_meaning(self):
        # path A->B->C->D: L^(r) knows exactly the paths with at most r edges
        g = Graph(list("ABCD"), [(0, 1, 1), (1, 2, 1), (2, 3, 1)])
        W = g.weight_matrix()
        L2 = extend_shortest_paths(W, W)
        self.assertEqual(L2[0][2], 2)
        self.assertEqual(L2[0][3], INF)
        self.assertEqual(extend_shortest_paths(L2, W)[0][3], 3)

    def test_random_against_bellman_ford(self):
        rng = random.Random(7)
        for trial in range(80):
            n = rng.randint(1, 8)
            g = random_graph(rng, n, rng.choice([0.2, 0.4, 0.7]), negative=trial % 2 == 1)
            ref = bellman_ford_all(n, g.edges)
            W = g.weight_matrix()
            self.assertEqual(slow_apsp(W), ref)
            self.assertEqual(faster_apsp(W), ref)

    def test_operation_counts(self):
        for n in range(2, 10):
            W = random_graph(random.Random(n), n, 0.5, False).weight_matrix()
            s1, s2 = Stats(), Stats()
            slow_apsp(W, s1)
            faster_apsp(W, s2)
            self.assertEqual(s1.products, n - 2)
            self.assertEqual(s2.products, (n - 2).bit_length())   # = ceil(lg(n - 1))
            self.assertEqual(s1.steps, (n - 2) * n ** 3)

    def test_travel_table(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "travel_minutes.csv")
        self.assertEqual(g.names, ["KL", "PJ", "SA", "KLG", "PTJ"])
        s1, s2 = Stats(), Stats()
        W = g.weight_matrix()
        D = faster_apsp(W, s2)
        self.assertEqual(slow_apsp(W, s1), D)
        self.assertEqual(D, [[0, 20, 38, 53, 35], [25, 0, 18, 33, 60], [47, 22, 0, 15, 82],
                             [64, 39, 17, 0, 99], [38, 52, 30, 45, 0]])
        self.assertEqual((s1.products, s1.steps, s2.products, s2.steps), (3, 375, 2, 250))


if __name__ == "__main__":
    unittest.main()
