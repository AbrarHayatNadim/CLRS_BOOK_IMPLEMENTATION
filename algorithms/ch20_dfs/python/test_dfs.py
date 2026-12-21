import random
import unittest
from pathlib import Path

from dfs import BACK, CROSS, FORWARD, TREE, cycles, dfs, load


def reach(adj):
    """Reference: R[u][v] is True if v is reachable from u by a path of at least one edge (Warshall)."""
    n = len(adj)
    R = [[False] * n for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            R[u][v] = True
    for k in range(n):
        for i in range(n):
            if R[i][k]:
                for j in range(n):
                    if R[k][j]:
                        R[i][j] = True
    return R


def random_digraph(rng, n, p):
    return [[v for v in range(n) if rng.random() < p] for _ in range(n)]


class DfsTests(unittest.TestCase):
    def test_empty_and_single(self):
        self.assertEqual(dfs([]).edges, [])
        r = dfs([[]])
        self.assertEqual((r.d, r.f, r.pi), ([1], [2], [None]))
        r = dfs([[0]])                                      # self-loop is a back edge
        self.assertEqual(r.edges, [(0, 0, BACK)])
        self.assertEqual(cycles(r), [[0, 0]])

    def test_random_properties(self):
        rng = random.Random(11)
        for _ in range(300):
            n = rng.randint(1, 10)
            adj = random_digraph(rng, n, rng.random() * 0.4)
            r = dfs(adj)
            d, f = r.d, r.f
            self.assertEqual(sorted(d + f), list(range(1, 2 * n + 1)))
            for u in range(n):                              # parenthesis theorem
                for v in range(n):
                    if u != v:
                        disjoint = f[u] < d[v] or f[v] < d[u]
                        nested = d[u] < d[v] < f[v] < f[u] or d[v] < d[u] < f[u] < f[v]
                        self.assertTrue(disjoint or nested)
            self.assertEqual(sorted((u, v) for u, v, _ in r.edges), sorted((u, v) for u in range(n) for v in adj[u]))
            for u, v, kind in r.edges:                      # each kind matches its interval relation
                if kind in (TREE, FORWARD):
                    self.assertTrue(d[u] < d[v] < f[v] < f[u])
                elif kind == BACK:
                    self.assertTrue(d[v] <= d[u] < f[u] <= f[v])
                else:
                    self.assertTrue(f[v] < d[u])
                if kind == TREE:
                    self.assertEqual(r.pi[v], u)
            R = reach(adj)
            has_cycle = any(R[u][u] for u in range(n))
            self.assertEqual(any(k == BACK for _, _, k in r.edges), has_cycle)   # Lemma 20.11
            for c in cycles(r):                             # every reported cycle is a real cycle
                self.assertEqual(c[0], c[-1])
                for a, b in zip(c, c[1:]):
                    self.assertIn(b, adj[a])

    def test_imports(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "imports.csv")
        r = dfs(g.adj)
        times = {g.names[v]: (r.d[v], r.f[v]) for v in range(len(g.names))}
        self.assertEqual(times, {"app": (1, 16), "api": (2, 13), "report": (14, 15), "db": (9, 12), "auth": (3, 8),
                                 "utils": (4, 7), "models": (10, 11), "config": (5, 6), "scheduler": (17, 18)})
        kinds = {(g.names[u], g.names[v]): k for u, v, k in r.edges}
        self.assertEqual(kinds[("models", "db")], BACK)
        self.assertEqual(kinds[("config", "auth")], BACK)
        self.assertEqual(kinds[("app", "db")], FORWARD)
        self.assertEqual(sorted(e for e, k in kinds.items() if k == CROSS),
                         [("models", "utils"), ("report", "models"), ("scheduler", "report")])
        self.assertEqual([[g.names[x] for x in c] for c in cycles(r)],
                         [["auth", "utils", "config", "auth"], ["db", "models", "db"]])


if __name__ == "__main__":
    unittest.main()
