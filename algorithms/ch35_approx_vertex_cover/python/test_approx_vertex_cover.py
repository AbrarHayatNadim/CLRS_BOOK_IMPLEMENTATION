import random
import unittest
from pathlib import Path

from approx_vertex_cover import approx_vertex_cover, is_cover, load, optimal_vertex_cover


class ApproxVertexCoverTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(approx_vertex_cover(0, []), (set(), []))
        self.assertEqual(approx_vertex_cover(3, []), (set(), []))        # no corridors: no cameras
        C, picked = approx_vertex_cover(2, [(0, 1)])
        self.assertEqual((C, picked), ({0, 1}, [(0, 1)]))                # worst case: 2 vs optimum 1
        self.assertEqual(len(optimal_vertex_cover(2, [(0, 1)])), 1)
        C, _ = approx_vertex_cover(4, [(0, 1), (0, 1), (2, 3)])          # duplicate edge
        self.assertEqual(C, {0, 1, 2, 3})

    def test_random_vs_brute_force(self):
        rng = random.Random(35)
        for trial in range(400):
            n = rng.randint(1, 9)
            p = rng.random()
            edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
            rng.shuffle(edges)
            C, picked = approx_vertex_cover(n, edges)
            opt = optimal_vertex_cover(n, edges)
            self.assertTrue(is_cover(edges, C))
            self.assertTrue(is_cover(edges, opt))
            ends = [x for e in picked for x in e]
            self.assertEqual(len(ends), len(set(ends)), "picked edges must form a matching")
            self.assertEqual(len(C), 2 * len(picked))
            self.assertGreaterEqual(len(opt), len(picked))               # lower bound from the matching
            self.assertLessEqual(len(C), 2 * len(opt))                   # Theorem 35.1
            # brute force really is minimum: no smaller subset covers
            for mask in range(1 << n):
                if bin(mask).count("1") < len(opt):
                    self.assertFalse(is_cover(edges, {i for i in range(n) if mask >> i & 1}))

    def test_mall(self):
        names, edges = load(Path(__file__).resolve().parents[1] / "data" / "mall_corridors.csv")
        C, picked = approx_vertex_cover(len(names), edges)
        self.assertEqual([(names[u], names[v]) for u, v in picked], [("ATR", "ENT"), ("FDC", "WC"), ("PRK", "ATM")])
        self.assertEqual(sorted(names[i] for i in C), ["ATM", "ATR", "ENT", "FDC", "PRK", "WC"])
        self.assertEqual(sorted(names[i] for i in optimal_vertex_cover(len(names), edges)), ["ATM", "CIN", "ENT", "FDC"])


if __name__ == "__main__":
    unittest.main()
