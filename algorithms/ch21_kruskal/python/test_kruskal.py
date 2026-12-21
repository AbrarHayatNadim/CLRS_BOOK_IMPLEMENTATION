import itertools
import random
import unittest
from pathlib import Path

from kruskal import DisjointSet, load, mst_kruskal


def is_spanning_tree(n, edges):
    ds = DisjointSet(n)
    for u, v, _ in edges:
        if ds.find_set(u) == ds.find_set(v):
            return False
        ds.union(u, v)
    return len(edges) == n - 1


def brute_force_mst_weight(n, edges):
    """Reference: try every subset of n - 1 edges; None if the graph is disconnected."""
    best = None
    for sub in itertools.combinations(edges, n - 1):
        if is_spanning_tree(n, sub):
            w = sum(e[2] for e in sub)
            best = w if best is None else min(best, w)
    return best


def components(n, edges):
    ds = DisjointSet(n)
    for u, v, _ in edges:
        ds.union(u, v)
    return len({ds.find_set(x) for x in range(n)})


class KruskalTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(mst_kruskal(0, []), [])
        self.assertEqual(mst_kruskal(1, []), [])
        self.assertEqual(mst_kruskal(2, [(0, 1, 5), (0, 1, 3)]), [(0, 1, 3)])     # parallel edges
        self.assertEqual(mst_kruskal(2, [(0, 0, 1), (0, 1, 4)]), [(0, 1, 4)])     # self-loop never chosen

    def test_disjoint_set(self):
        ds = DisjointSet(5)
        ds.union(0, 1); ds.union(3, 4); ds.union(1, 4)
        self.assertEqual(len({ds.find_set(x) for x in (0, 1, 3, 4)}), 1)
        self.assertNotEqual(ds.find_set(2), ds.find_set(0))

    def test_random_vs_brute_force(self):
        rng = random.Random(21)
        for _ in range(300):
            n = rng.randint(1, 6)
            pairs = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.6]
            edges = [(u, v, rng.randint(1, 9)) for u, v in pairs]                # small weights: many ties
            A = mst_kruskal(n, edges)
            self.assertEqual(len(A), n - components(n, edges))                 # spanning forest
            self.assertTrue(is_spanning_tree(n, A) or components(n, edges) > 1)
            best = brute_force_mst_weight(n, edges)
            if best is not None:
                self.assertEqual(sum(e[2] for e in A), best)

    def test_fibre_routes(self):
        net = load(Path(__file__).resolve().parents[1] / "data" / "fibre_routes.csv")
        A = mst_kruskal(len(net.names), net.edges)
        self.assertEqual([(net.names[u], net.names[v], w) for u, v, w in A],
                         [("DHK", "NGJ", 20), ("NGJ", "MSG", 25), ("DHK", "GZP", 35), ("NSD", "NGJ", 45),
                          ("DHK", "MNK", 60), ("NSD", "KSG", 60), ("GZP", "TGL", 70)])
        self.assertEqual(sum(w for *_, w in A), 315)
        self.assertEqual(brute_force_mst_weight(len(net.names), net.edges), 315)


if __name__ == "__main__":
    unittest.main()
