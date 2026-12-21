import random
import unittest
from pathlib import Path

from approx_tsp import approx_tsp_tour, dist, load, mst_cost, optimal_tour, preorder, tour_cost


def kruskal_cost(c):
    n = len(c)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    total = 0.0
    for w, u, v in sorted((c[u][v], u, v) for u in range(n) for v in range(u + 1, n)):
        a, b = find(u), find(v)
        if a != b:
            parent[a] = b
            total += w
    return total


class ApproxTspTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(approx_tsp_tour([[0.0]], 0)[0], [0])
        self.assertEqual(tour_cost([[0.0]], [0]), 0.0)
        c = [[0, 5], [5, 0]]
        H, _ = approx_tsp_tour(c, 0)
        self.assertEqual((H, tour_cost(c, H)), ([0, 1], 10))
        self.assertEqual(optimal_tour(c, 0)[1], 10)
        pts = [(0, 0), (0, 0), (3, 4)]                     # duplicate location
        c = [[dist(a, b) for b in pts] for a in pts]
        self.assertAlmostEqual(tour_cost(c, approx_tsp_tour(c, 0)[0]), 10.0)

    def test_preorder(self):
        #      0
        #    /   \
        #   1     2
        #  / \
        # 3   4
        self.assertEqual(preorder([None, 0, 0, 1, 1], 0), [0, 1, 3, 4, 2])

    def test_random_metric_vs_brute_force(self):
        rng = random.Random(352)
        worst = 1.0
        for trial in range(250):
            n = rng.randint(2, 8)
            pts = [(rng.randint(0, 30), rng.randint(0, 30)) for _ in range(n)]
            c = [[dist(a, b) for b in pts] for a in pts]
            H, pi = approx_tsp_tour(c, 0)
            opt, opt_cost = optimal_tour(c, 0)
            self.assertEqual(H[0], 0)
            self.assertEqual(sorted(H), list(range(n)))     # a tour visits every stop once
            self.assertAlmostEqual(mst_cost(c, pi), kruskal_cost(c))   # Prim gives a minimum spanning tree
            self.assertLessEqual(mst_cost(c, pi), opt_cost + 1e-9)      # c(T) <= c(H*)
            h = tour_cost(c, H)
            self.assertLessEqual(h, 2 * mst_cost(c, pi) + 1e-9)        # c(H) <= c(W) = 2 c(T)
            self.assertLessEqual(opt_cost, h + 1e-9)
            if opt_cost > 0:
                self.assertLessEqual(h / opt_cost, 2.0 + 1e-9)          # Theorem 35.2
                worst = max(worst, h / opt_cost)
        self.assertGreater(worst, 1.0)                     # the approximation is not always optimal

    def test_delivery(self):
        st = load(Path(__file__).resolve().parents[1] / "data" / "delivery_stops.csv")
        c = st.matrix()
        H, pi = approx_tsp_tour(c, 0)
        self.assertEqual([st.codes[v] for v in H], ["DEP", "KLS", "KPG", "SBH", "CHR", "PCH", "KLG", "SRD"])
        self.assertEqual(round(mst_cost(c, pi), 1), 55.2)
        self.assertEqual(round(tour_cost(c, H), 1), 101.2)
        opt, oc = optimal_tour(c, 0)
        self.assertEqual([st.codes[v] for v in opt], ["DEP", "PCH", "KLG", "SBH", "KPG", "KLS", "CHR", "SRD"])
        self.assertEqual(round(oc, 1), 72.0)


if __name__ == "__main__":
    unittest.main()
