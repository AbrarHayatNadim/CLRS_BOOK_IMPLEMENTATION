import random
import unittest
from pathlib import Path

from bfs import bfs, load, print_path


def brute_distances(adj, s):
    """Reference: Bellman-Ford style relaxation with unit weights until nothing changes."""
    INF = float("inf")
    d = [INF] * len(adj)
    d[s] = 0
    changed = True
    while changed:
        changed = False
        for u in range(len(adj)):
            for v in adj[u]:
                if d[u] + 1 < d[v]:
                    d[v] = d[u] + 1
                    changed = True
    return [None if x == INF else x for x in d]


def random_graph(rng, n, p, directed):
    adj = [[] for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u != v and (directed or u < v) and rng.random() < p:
                adj[u].append(v)
                if not directed:
                    adj[v].append(u)
    return adj


class BfsTests(unittest.TestCase):
    def test_single_vertex(self):
        d, pi = bfs([[]], 0)
        self.assertEqual((d, pi), ([0], [None]))
        self.assertEqual(print_path(pi, 0, 0), [0])

    def test_unreachable(self):
        d, pi = bfs([[1], [0], []], 0)
        self.assertEqual(d, [0, 1, None])
        self.assertIsNone(print_path(pi, 0, 2))

    def test_random_vs_brute_force(self):
        rng = random.Random(7)
        for trial in range(300):
            n = rng.randint(1, 12)
            adj = random_graph(rng, n, rng.random() * 0.5, directed=trial % 2 == 0)
            s = rng.randrange(n)
            d, pi = bfs(adj, s)
            self.assertEqual(d, brute_distances(adj, s))
            for v in range(n):                         # every PRINT-PATH is a real shortest path
                p = print_path(pi, s, v)
                if d[v] is None:
                    self.assertIsNone(p)
                else:
                    self.assertEqual((p[0], p[-1], len(p) - 1), (s, v, d[v]))
                    for a, b in zip(p, p[1:]):
                        self.assertIn(b, adj[a])

    def test_kl_rail(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "kl_rail.csv")
        s = g.names.index("SEN")
        d, pi = bfs(g.adj, s)
        self.assertEqual(dict(zip(g.names, d)),
                         {"SEN": 0, "PSN": 1, "HT": 1, "MJ": 2, "BB": 2, "TTW": 3, "KLCC": 3, "CSL": 2, "TRX": 3})
        name = lambda p: [g.names[x] for x in p]
        self.assertEqual(name(print_path(pi, s, g.names.index("TTW"))), ["SEN", "PSN", "MJ", "TTW"])
        self.assertEqual(name(print_path(pi, s, g.names.index("TRX"))), ["SEN", "PSN", "BB", "TRX"])
        order = []
        bfs(g.adj, s, on_step=lambda e, u, v, *rest: order.append(g.names[u]) if e == "dequeue" else None)
        self.assertEqual(order, ["SEN", "PSN", "HT", "MJ", "BB", "CSL", "TTW", "KLCC", "TRX"])


if __name__ == "__main__":
    unittest.main()
