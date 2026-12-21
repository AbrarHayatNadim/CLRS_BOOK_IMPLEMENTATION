import random
import unittest
from pathlib import Path

from dag_shortest_paths import INF, critical_path, dag_shortest_paths, load, path_to, topological_sort


def random_dag(rng, n, p, lo, hi):
    """Edges only go from a lower to a higher rank of a random permutation, so the graph is acyclic."""
    perm = list(range(n))
    rng.shuffle(perm)
    adj = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                adj[perm[i]].append((perm[j], rng.randint(lo, hi)))
    return adj


def brute_paths(adj, s):
    """All path weights from s, by enumerating every path (fine for a small DAG)."""
    best_min, best_max = [INF] * len(adj), [-INF] * len(adj)

    def go(u, total):
        best_min[u] = min(best_min[u], total)
        best_max[u] = max(best_max[u], total)
        for v, w in adj[u]:
            go(v, total + w)
    go(s, 0)
    return best_min, best_max


class DagShortestPathsTests(unittest.TestCase):
    def test_single_vertex_and_unreachable(self):
        self.assertEqual(dag_shortest_paths([[]], 0), ([0], [0], [None]))
        order, d, pi = dag_shortest_paths([[(1, 3)], [], [(1, -9)]], 0)
        self.assertEqual(d, [0, 3, INF])
        self.assertEqual(pi, [None, 0, None])

    def test_topological_order_is_valid(self):
        rng = random.Random(7)
        for _ in range(100):
            adj = random_dag(rng, rng.randint(1, 9), 0.4, -5, 9)
            order = topological_sort(adj)
            rank = {v: i for i, v in enumerate(order)}
            self.assertEqual(sorted(order), list(range(len(adj))))
            for u, out in enumerate(adj):
                for v, _ in out:
                    self.assertLess(rank[u], rank[v])

    def test_cycle_rejected(self):
        with self.assertRaises(ValueError):
            topological_sort([[(1, 1)], [(2, 1)], [(0, 1)]])

    def test_random_against_path_enumeration(self):
        rng = random.Random(22)
        for trial in range(300):
            n = rng.randint(1, 8)
            adj = random_dag(rng, n, 0.45, -6, 9)
            s = rng.randrange(n)
            lo, hi = brute_paths(adj, s)
            _, d, pi = dag_shortest_paths(adj, s)
            self.assertEqual(d, lo, f"trial {trial}")
            neg = [[(v, -w) for v, w in out] for out in adj]     # longest path via negated weights
            _, dn, _ = dag_shortest_paths(neg, s)
            self.assertEqual([-x if x != INF else -INF for x in dn], hi)
            for v in range(n):                                    # pi path really has weight d[v]
                if d[v] != INF:
                    p = path_to(pi, v)
                    self.assertEqual(p[0], s)
                    self.assertEqual(sum(dict(adj[a])[b] for a, b in zip(p, p[1:])), d[v])

    def test_project(self):
        p = load(Path(__file__).resolve().parents[1] / "data" / "project_tasks.csv")
        order, earliest, path = critical_path(p, "S", "L")
        N = p.names
        self.assertEqual([N[v] for v in order], ["S", "R", "U", "B", "I", "A", "L"])
        self.assertEqual(dict(zip(N, earliest)), {"S": 0, "R": 5, "B": 17, "U": 13, "A": 27, "I": 21, "L": 29})
        self.assertEqual([N[v] for v in path], ["S", "R", "B", "I", "A", "L"])


if __name__ == "__main__":
    unittest.main()
