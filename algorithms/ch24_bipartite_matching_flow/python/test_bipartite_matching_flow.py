import random
import unittest
from pathlib import Path

from bipartite_matching_flow import build_flow_network, load, maximum_matching


def brute_max_matching(nl, nr, pairs):
    adj = [sorted({r for l2, r in pairs if l2 == l}) for l in range(nl)]

    def best(l, used):
        if l == nl:
            return 0
        b = best(l + 1, used)                       # leave l unmatched
        for r in adj[l]:
            if r not in used:
                b = max(b, 1 + best(l + 1, used | {r}))
        return b
    return best(0, frozenset())


class BipartiteMatchingFlowTests(unittest.TestCase):
    def check_matching(self, nl, nr, pairs, M):
        self.assertEqual(len({l for l, _ in M}), len(M), "each driver at most once")
        self.assertEqual(len({r for _, r in M}), len(M), "each order at most once")
        for e in M:
            self.assertIn(e, set(pairs), "only qualified pairs")

    def test_edges(self):
        self.assertEqual(maximum_matching(0, 0, [])[0], [])
        self.assertEqual(maximum_matching(3, 2, [])[0], [])
        self.assertEqual(maximum_matching(1, 1, [(0, 0)])[0], [(0, 0)])
        self.assertEqual(maximum_matching(2, 1, [(0, 0), (1, 0)])[0], [(0, 0)])
        self.assertEqual(len(maximum_matching(2, 2, [(0, 0), (0, 0), (1, 1)])[0]), 2)   # duplicate pair ignored

    def test_needs_rerouting(self):
        # DFS first matches 0-0; matching 1 then needs the path s-1-0-(back)0-1-t.
        M, k, _, _ = maximum_matching(2, 2, [(0, 0), (0, 1), (1, 0)])
        self.assertEqual(M, [(0, 1), (1, 0)])
        self.assertEqual(k, 2)

    def test_random_vs_brute_force(self):
        rng = random.Random(5)
        for trial in range(400):
            nl, nr = rng.randint(0, 6), rng.randint(0, 6)
            p = rng.choice([0.2, 0.35, 0.5, 0.8])
            pairs = [(l, r) for l in range(nl) for r in range(nr) if rng.random() < p]
            rng.shuffle(pairs)
            M, k, net, f = maximum_matching(nl, nr, pairs)
            self.check_matching(nl, nr, pairs, M)
            self.assertEqual(len(M), brute_max_matching(nl, nr, pairs), "maximum size")
            self.assertEqual(k, len(M), "each unit augmenting path adds one match")
            self.assertTrue(all(x in (0, 1) for x in f), "integral flow")
            for x in range(1, net.n - 1):                           # conservation at every driver and order
                inflow = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if v == x)
                out = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if u == x)
                self.assertEqual(inflow, out)

    def test_network_shape(self):
        net, s, t = build_flow_network(2, 3, [(0, 1), (1, 2)])
        self.assertEqual((net.n, s, t), (7, 0, 6))
        self.assertEqual(len(net.edges), 2 + 2 + 3)
        self.assertTrue(all(c == 1 for _, _, c in net.edges))

    def test_drivers(self):
        inst = load(Path(__file__).resolve().parents[1] / "data" / "qualified.csv")
        M, k, _, _ = maximum_matching(len(inst.drivers), len(inst.orders), inst.pairs)
        named = [(inst.drivers[l], inst.orders[r]) for l, r in M]
        self.assertEqual(named, [("Aiman", "O2"), ("Bala", "O1"), ("Chen", "O4"), ("Devi", "O3")])
        self.assertEqual(k, 4)
        self.assertEqual(brute_max_matching(len(inst.drivers), len(inst.orders), inst.pairs), 4)


if __name__ == "__main__":
    unittest.main()
