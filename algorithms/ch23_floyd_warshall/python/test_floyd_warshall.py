import heapq
import random
import unittest
from pathlib import Path

from floyd_warshall import INF, Graph, floyd_warshall, has_negative_cycle, load, path, report


def bellman_ford(n, edges, s):
    """Reference: distances from s, and whether a negative cycle is reachable from s."""
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if d[u] < INF and d[u] + w < d[v]:
                d[v] = d[u] + w
    neg = any(d[u] < INF and d[u] + w < d[v] for u, v, w in edges)
    return d, neg


def dijkstra(n, edges, s):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    d = [INF] * n
    d[s] = 0
    pq = [(0, s)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > d[u]:
            continue
        for v, w in adj[u]:
            if du + w < d[v]:
                d[v] = du + w
                heapq.heappush(pq, (d[v], v))
    return d


def random_graph(rng, n, p, negative):
    h = [rng.randint(0, 10) for _ in range(n)]
    edges = []
    for u in range(n):
        for v in range(n):
            if u != v and rng.random() < p:
                w = rng.randint(1, 20)
                edges.append((u, v, w + h[u] - h[v] if negative else w))   # potentials: no negative cycle
    return edges


class FloydWarshallTests(unittest.TestCase):
    def test_tiny(self):
        D, Pi, up = floyd_warshall(Graph(["A"]).weight_matrix())
        self.assertEqual((D, Pi, up), ([[0]], [[None]], [0]))
        D, Pi, _ = floyd_warshall(Graph(["A", "B"], [(0, 1, 4)]).weight_matrix())
        self.assertEqual(D, [[0, 4], [INF, 0]])
        self.assertIsNone(path(Pi, 1, 0))
        self.assertEqual(path(Pi, 0, 1), [0, 1])

    def test_random_against_dijkstra_and_bellman_ford(self):
        rng = random.Random(11)
        for trial in range(120):
            n = rng.randint(1, 8)
            neg = trial % 2 == 1
            edges = random_graph(rng, n, rng.choice([0.2, 0.4, 0.7]), neg)
            W = Graph([str(i) for i in range(n)], edges).weight_matrix()
            D, Pi, _ = floyd_warshall(W)
            self.assertFalse(has_negative_cycle(D))
            for s in range(n):
                ref = bellman_ford(n, edges, s)[0] if neg else dijkstra(n, edges, s)
                self.assertEqual(D[s], ref)
                for t in range(n):                         # the predecessor path really has weight D[s][t]
                    p = path(Pi, s, t)
                    if D[s][t] >= INF:
                        self.assertIsNone(p)
                    else:
                        self.assertEqual(sum(W[a][b] for a, b in zip(p, p[1:])), D[s][t])
                        self.assertEqual((p[0], p[-1]), (s, t))

    def test_negative_cycle_detection(self):
        rng = random.Random(5)
        for trial in range(100):
            n = rng.randint(2, 7)
            edges = random_graph(rng, n, 0.4, False)
            if trial % 2 == 0:                                 # plant a cycle a -> b -> a of negative total weight
                a, b = rng.sample(range(n), 2)
                edges += [(a, b, -rng.randint(5, 9)), (b, a, rng.randint(1, 4))]
            D, _, _ = floyd_warshall(Graph([str(i) for i in range(n)], edges).weight_matrix())
            expect = any(bellman_ford(n, edges, s)[1] for s in range(n))
            self.assertEqual(has_negative_cycle(D), expect)
            if trial % 2 == 0:
                self.assertTrue(expect)

    def test_warehouses(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "warehouse_routes.csv")
        self.assertEqual(g.names, ["PKG", "SA", "BGI", "NLI", "KLIA"])
        D, Pi, up = floyd_warshall(g.weight_matrix())
        self.assertEqual(D, [[0, 30, 70, 95, 115], [35, 0, 40, 65, 85], [80, 45, 0, 25, 45],
                             [100, 95, 50, 0, 20], [80, 75, 30, 55, 0]])
        self.assertEqual(up, [2, 5, 4, 3, 3])
        self.assertEqual(path(Pi, 0, 4), [0, 1, 2, 3, 4])
        self.assertEqual(report(g)[-2], "Route PKG -> KLIA: PKG -> SA -> BGI -> NLI -> KLIA (115 min)")


if __name__ == "__main__":
    unittest.main()
