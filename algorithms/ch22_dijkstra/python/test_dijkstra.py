import itertools
import random
import unittest
from pathlib import Path

from dijkstra import INF, dijkstra, load, path_to


def floyd_warshall(n, adj):
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, out in enumerate(adj):
        for v, w in out:
            D[u][v] = min(D[u][v], w)
    for k, i, j in itertools.product(range(n), repeat=3):
        if D[i][k] + D[k][j] < D[i][j]:
            D[i][j] = D[i][k] + D[k][j]
    return D


class DijkstraTests(unittest.TestCase):
    def test_single_vertex_and_unreachable(self):
        self.assertEqual(dijkstra([[]], 0), ([0], [0], [None]))
        order, d, pi = dijkstra([[(1, 4)], [], [(0, 1)]], 0)
        self.assertEqual(d, [0, 4, INF])
        self.assertEqual(pi, [None, 0, None])

    def test_zero_weights_and_parallel_edges(self):
        _, d, _ = dijkstra([[(1, 0), (1, 5), (2, 7)], [(2, 0)], []], 0)
        self.assertEqual(d, [0, 0, 0])

    def test_negative_weight_rejected(self):
        with self.assertRaises(ValueError):
            dijkstra([[(1, -1)], []], 0)

    def test_random_against_floyd_warshall(self):
        rng = random.Random(22)
        for trial in range(400):
            n = rng.randint(1, 8)
            adj = [[] for _ in range(n)]
            for _ in range(rng.randint(0, 20)):
                adj[rng.randrange(n)].append((rng.randrange(n), rng.randint(0, 12)))
            s = rng.randrange(n)
            order, d, pi = dijkstra(adj, s)
            self.assertEqual(d, floyd_warshall(n, adj)[s], f"trial {trial}")
            self.assertEqual([d[u] for u in order], sorted(d[u] for u in order))   # settled in non-decreasing d
            for v in range(n):
                if d[v] not in (0, INF):
                    p = path_to(pi, v)
                    self.assertEqual(p[0], s)
                    self.assertEqual(sum(min(w for x, w in adj[a] if x == b) for a, b in zip(p, p[1:])), d[v])

    def test_roads(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "roads.csv")
        order, d, pi = dijkstra(g.adj, g.names.index("SA"))
        N = g.names
        self.assertEqual([N[u] for u in order], ["SA", "SJ", "PC", "PJ", "BS", "KLC", "CH"])
        self.assertEqual(dict(zip(N, d)), {"SA": 0, "SJ": 12, "PC": 20, "PJ": 22, "BS": 31, "KLC": 39, "CH": 51})
        self.assertEqual([N[v] for v in path_to(pi, N.index("CH"))], ["SA", "SJ", "PJ", "BS", "KLC", "CH"])


if __name__ == "__main__":
    unittest.main()
