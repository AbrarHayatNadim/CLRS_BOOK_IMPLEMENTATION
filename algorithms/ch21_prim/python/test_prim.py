import itertools
import random
import unittest
from pathlib import Path

from prim import INF, MinHeap, load, mst_prim


def spanning_tree(n, edges):
    p = list(range(n))

    def find(x):
        while p[x] != x:
            x = p[x]
        return x
    for u, v, _ in edges:
        a, b = find(u), find(v)
        if a == b:
            return False
        p[a] = b
    return len(edges) == n - 1


def brute_force_mst_weight(n, edges):
    """Reference: try every subset of n - 1 edges; None if the graph is disconnected."""
    best = None
    for sub in itertools.combinations(edges, n - 1):
        if spanning_tree(n, sub):
            w = sum(e[2] for e in sub)
            best = w if best is None else min(best, w)
    return best


def to_adj(n, edges):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


class PrimTests(unittest.TestCase):
    def test_heap(self):
        rng = random.Random(2)
        key = [rng.randint(0, 50) for _ in range(40)]
        h = MinHeap(key)
        for v in range(40):
            h.insert(v)
        for v in rng.sample(range(40), 15):
            h.decrease_key(v, key[v] - rng.randint(0, 10))
        out = [h.extract_min() for _ in range(40)]
        self.assertEqual(out, sorted(range(40), key=lambda v: (key[v], v)))

    def test_edges(self):
        self.assertEqual(mst_prim([[]], 0), ([0], [0], [None]))
        order, key, pi = mst_prim(to_adj(3, [(0, 1, 4)]), 0)      # vertex 2 unreachable: key stays infinite
        self.assertEqual((key, pi), ([0, 4, INF], [None, 0, None]))
        _, key, pi = mst_prim(to_adj(2, [(0, 1, 5), (0, 1, 3)]), 0)   # parallel edges: the lighter one wins
        self.assertEqual(key[1], 3)

    def test_random_vs_brute_force(self):
        rng = random.Random(21)
        checked = 0
        for _ in range(400):
            n = rng.randint(1, 6)
            edges = [(u, v, rng.randint(1, 9)) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.6]
            best = brute_force_mst_weight(n, edges)
            if best is None:
                continue
            r = rng.randrange(n)
            order, key, pi = mst_prim(to_adj(n, edges), r)
            tree = [(pi[v], v, key[v]) for v in range(n) if v != r]
            self.assertTrue(spanning_tree(n, tree))
            for u, v, w in tree:                               # each tree edge is a real edge of that weight
                self.assertIn((v, w), to_adj(n, edges)[u])
            self.assertEqual(sum(w for *_, w in tree), best)
            checked += 1
        self.assertGreater(checked, 250)

    def test_power_lines(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "power_lines.csv")
        order, key, pi = mst_prim(g.adj, g.names.index("SBN"))
        self.assertEqual([g.names[v] for v in order], ["SBN", "NLI", "RBU", "TPN", "PD", "KPH", "BHU", "KKL"])
        lines = [(g.names[pi[v]], g.names[v], key[v]) for v in order if pi[v] is not None]
        self.assertEqual(lines, [("SBN", "NLI", 25), ("SBN", "RBU", 28), ("RBU", "TPN", 22), ("SBN", "PD", 32),
                                 ("TPN", "KPH", 33), ("KPH", "BHU", 30), ("SBN", "KKL", 40)])
        edges = []
        for u in range(len(g.names)):
            edges += [(u, v, w) for v, w in g.adj[u] if u < v]
        self.assertEqual(brute_force_mst_weight(len(g.names), edges), 210)


if __name__ == "__main__":
    unittest.main()
