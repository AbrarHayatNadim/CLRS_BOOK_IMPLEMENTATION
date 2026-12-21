import random
import unittest
from collections import deque
from pathlib import Path

from transitive_closure import Graph, load, mutual_pairs, report, transitive_closure


def bfs_closure(n, edges):
    """Reference: breadth-first search from every vertex."""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    T = []
    for s in range(n):
        seen = [0] * n
        seen[s] = 1
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = 1
                    q.append(v)
        T.append(seen)
    return T


def boolean_power_closure(n, edges):
    """Second reference: repeat T = T OR (T AND T) (Boolean matrix squaring) until nothing changes."""
    T = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for u, v in edges:
        T[u][v] = 1
    while True:
        U = [[int(any(T[i][k] and T[k][j] for k in range(n))) for j in range(n)] for i in range(n)]
        if U == T:
            return T
        T = U


class TransitiveClosureTests(unittest.TestCase):
    def test_tiny(self):
        self.assertEqual(transitive_closure(0, [])[0], [])
        self.assertEqual(transitive_closure(1, [])[0], [[1]])
        self.assertEqual(transitive_closure(3, [(0, 1), (1, 2)])[0], [[1, 1, 1], [0, 1, 1], [0, 0, 1]])
        self.assertEqual(transitive_closure(2, [(0, 0), (0, 1), (0, 1)])[0], [[1, 1], [0, 1]])   # loop, duplicate

    def test_cycle_is_complete(self):
        n = 5
        T, _ = transitive_closure(n, [(i, (i + 1) % n) for i in range(n)])
        self.assertTrue(all(all(r) for r in T))
        self.assertEqual(len(mutual_pairs(T)), n * (n - 1) // 2)

    def test_random_against_bfs_and_squaring(self):
        rng = random.Random(3)
        for _ in range(150):
            n = rng.randint(1, 9)
            p = rng.choice([0.1, 0.2, 0.35])
            edges = [(u, v) for u in range(n) for v in range(n) if u != v and rng.random() < p]
            T, added = transitive_closure(n, edges)
            self.assertEqual(T, bfs_closure(n, edges))
            self.assertEqual(T, boolean_power_closure(n, edges))
            direct = len(set(edges))
            self.assertEqual(sum(added), sum(map(sum, T)) - n - direct)

    def test_approval_hierarchy(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "approval_rights.csv")
        self.assertEqual(g.names, ["CFO", "FC", "APM", "ARM", "APC", "ARC"])
        T, added = transitive_closure(len(g.names), g.edges)
        self.assertEqual(T, [[1, 1, 1, 1, 1, 1], [0, 1, 1, 1, 1, 1], [0, 0, 1, 1, 1, 1],
                             [0, 0, 1, 1, 1, 1], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1]])
        self.assertEqual(added, [0, 2, 3, 3, 0, 0])
        self.assertEqual(mutual_pairs(T), [(2, 3)])
        self.assertIn("Direct rights: 7  Total rights after closure: 15  New indirect rights: 8", report(g))


if __name__ == "__main__":
    unittest.main()
