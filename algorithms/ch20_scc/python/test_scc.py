import random
import unittest
from pathlib import Path

from scc import internal_flow, load, strongly_connected_components, transpose


def reach(adj):
    """Reference: reflexive-transitive closure by Warshall."""
    n = len(adj)
    R = [[u == v for v in range(n)] for u in range(n)]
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


class SccTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(strongly_connected_components([])[0], [])
        self.assertEqual(strongly_connected_components([[]])[0], [[0]])
        self.assertEqual(strongly_connected_components([[0]])[0], [[0]])          # self-loop
        self.assertEqual(strongly_connected_components([[1], []])[0], [[0], [1]])
        self.assertEqual(strongly_connected_components([[1], [0]])[0], [[0, 1]])
        self.assertEqual(transpose([[1, 2], [2], []]), [[], [0], [0, 1]])

    def test_random_vs_reachability(self):
        rng = random.Random(3)
        for _ in range(300):
            n = rng.randint(1, 12)
            adj = [[v for v in range(n) if rng.random() < rng.choice((0.1, 0.2, 0.35))] for _ in range(n)]
            comps, _ = strongly_connected_components(adj)
            self.assertEqual(sorted(v for c in comps for v in c), list(range(n)))     # a partition
            which = {v: k for k, c in enumerate(comps) for v in c}
            R = reach(adj)
            for u in range(n):
                for v in range(n):
                    self.assertEqual(which[u] == which[v], R[u][v] and R[v][u])
            for u in range(n):                          # components come out in topological order of G^SCC
                for v in adj[u]:
                    self.assertLessEqual(which[u], which[v])

    def test_payments(self):
        g = load(Path(__file__).resolve().parents[1] / "data" / "payments.csv")
        comps, f = strongly_connected_components(g.adj)
        self.assertEqual([[g.names[v] for v in c] for c in comps], [["A", "C", "B"], ["D", "F", "E"], ["G", "H"], ["I"]])
        self.assertEqual(f, [12, 11, 10, 9, 8, 7, 18, 17, 16])                    # D E F G H I A B C
        self.assertEqual([internal_flow(g, c) for c in comps], [142500, 87500, 17800, 0])


if __name__ == "__main__":
    unittest.main()
