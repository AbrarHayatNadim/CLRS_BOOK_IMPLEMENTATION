import itertools
import random
import unittest
from pathlib import Path

from topological_sort import CycleError, load, topological_sort


def valid(order, adj):
    pos = {v: k for k, v in enumerate(order)}
    return sorted(order) == list(range(len(adj))) and all(pos[u] < pos[v] for u in range(len(adj)) for v in adj[u])


class TopologicalSortTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(topological_sort([])[0], [])
        self.assertEqual(topological_sort([[]])[0], [0])
        self.assertEqual(topological_sort([[], []])[0], [1, 0])     # later roots finish later, so go first
        with self.assertRaises(CycleError):
            topological_sort([[0]])                                 # a job that waits for itself
        with self.assertRaises(CycleError):
            topological_sort([[1], [2], [0]])

    def test_random_dags(self):
        rng = random.Random(5)
        for _ in range(300):
            n = rng.randint(1, 12)
            perm = list(range(n)); rng.shuffle(perm)
            adj = [[] for _ in range(n)]
            for i in range(n):
                for j in range(i + 1, n):
                    if rng.random() < 0.3:
                        adj[perm[i]].append(perm[j])
            order, d, f = topological_sort(adj)
            self.assertTrue(valid(order, adj))
            self.assertEqual(order, sorted(range(n), key=lambda v: -f[v]))   # decreasing finish time

    def test_exists_iff_brute_force_finds_one(self):
        rng = random.Random(9)
        for _ in range(300):
            n = rng.randint(1, 6)
            adj = [[v for v in range(n) if rng.random() < 0.25] for _ in range(n)]
            brute = any(valid(list(p), adj) for p in itertools.permutations(range(n)))
            try:
                order = topological_sort(adj)[0]
                self.assertTrue(brute and valid(order, adj))
            except CycleError:
                self.assertFalse(brute)

    def test_etl_jobs(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "etl_jobs.csv")
        order, d, f = topological_sort(g.adj)
        self.assertEqual([g.names[v] for v in order], ["fx_rates", "card_ext", "core_ext", "clean_txn", "aml", "risk",
                                                       "gl_post", "mis_rpt", "dashboard"])
        self.assertEqual(f, [14, 13, 16, 8, 10, 12, 18, 7, 6])
        self.assertTrue(valid(order, g.adj))


if __name__ == "__main__":
    unittest.main()
