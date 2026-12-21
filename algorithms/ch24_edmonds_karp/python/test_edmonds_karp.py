import random
import unittest
from itertools import combinations
from pathlib import Path

from edmonds_karp import (bfs_path, dfs_path, edmonds_karp, ford_fulkerson, load, make_network, min_cut,
                          path_vertices)


def random_network(rng, n, p=0.65, cmax=9):
    """Random network on n vertices without antiparallel edges (s = 0, t = n - 1)."""
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                a, b = (u, v) if rng.random() < 0.75 else (v, u)
                edges.append((a, b, rng.randint(0, cmax)))
    rng.shuffle(edges)
    return make_network([f"v{i}" for i in range(n)], edges)


def brute_min_cut(net, s, t):
    others = [v for v in range(len(net.names)) if v not in (s, t)]
    best = None
    for k in range(len(others) + 1):
        for extra in combinations(others, k):
            S = {s, *extra}
            c = sum(cap for u, v, cap in net.edges if u in S and v not in S)
            best = c if best is None else min(best, c)
    return best


class EdmondsKarpTests(unittest.TestCase):
    def check_flow(self, net, f, s, t, value):
        for i, (u, v, c) in enumerate(net.edges):
            self.assertTrue(0 <= f[i] <= c, "capacity constraint")
        for x in range(len(net.names)):
            if x in (s, t):
                continue
            inflow = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if v == x)
            out = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if u == x)
            self.assertEqual(inflow, out, "flow conservation")
        into_t = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if v == t) - \
            sum(f[i] for i, (u, v, _) in enumerate(net.edges) if u == t)
        self.assertEqual(into_t, value)

    def test_edges(self):
        self.assertEqual(edmonds_karp(make_network(["s", "t"], []), 0, 1)[0], 0)
        self.assertEqual(edmonds_karp(make_network(["s", "t"], [(0, 1, 5)]), 0, 1)[0], 5)
        self.assertEqual(edmonds_karp(make_network(["s", "a", "t"], [(0, 1, 3), (1, 2, 0)]), 0, 2)[0], 0)
        with self.assertRaises(ValueError):
            make_network(["a", "b"], [(0, 1, 1), (1, 0, 1)])

    def test_bfs_beats_dfs_on_classic_bad_case(self):
        # CLRS Figure 24.7 style: DFS can zig-zag across the middle edge; BFS needs only 2 paths.
        big = 1000
        net = make_network(["s", "u", "v", "t"], [(0, 1, big), (1, 2, 1), (0, 2, big), (1, 3, big), (2, 3, big)])
        net2 = make_network(["s", "u", "v", "t"], [(1, 2, 1), (0, 1, big), (0, 2, big), (1, 3, big), (2, 3, big)])
        self.assertEqual(len(edmonds_karp(net, 0, 3)[2]), 2)
        value, _, aug = ford_fulkerson(net2, 0, 3, dfs_path)
        self.assertEqual(value, 2 * big)
        self.assertGreater(len(aug), 2)

    def test_random_vs_min_cut_and_dfs(self):
        rng = random.Random(11)
        for trial in range(300):
            n = rng.randint(2, 9)
            net = random_network(rng, n)
            s, t = 0, n - 1
            lens = []

            def hook(event, info, f):
                if event == "path":
                    p, cf, dist = info
                    lens.append(len(p))
                    self.assertEqual(dist[t], len(p), "BFS path is a shortest path")

            value, f, aug = edmonds_karp(net, s, t, on_step=hook)
            self.check_flow(net, f, s, t, value)
            self.assertEqual(value, brute_min_cut(net, s, t), "max-flow min-cut theorem")
            self.assertEqual(value, ford_fulkerson(net, s, t, dfs_path)[0], "agrees with DFS Ford-Fulkerson")
            self.assertEqual(lens, sorted(lens), "shortest-path distance never decreases (Lemma 24.7)")
            self.assertLessEqual(len(aug), max(1, len(net.names) * len(net.edges)), "O(VE) augmentations")
            S, cut = min_cut(net, f, s)
            self.assertNotIn(t, S)
            self.assertEqual(sum(net.edges[i][2] for i in cut), value)

    def test_fibre_links(self):
        net = load(Path(__file__).resolve().parents[1] / "data" / "fibre_links.csv")
        s, t = net.names.index("CYB"), net.names.index("JHB")
        value, f, aug = edmonds_karp(net, s, t)
        self.assertEqual(value, 8)
        self.assertEqual([len(p) for p, _ in aug], [3, 3, 4, 6])
        self.assertEqual([cf for _, cf in aug], [2, 4, 1, 1])
        self.assertEqual([net.names[v] for v in path_vertices(net, s, aug[3][0])],
                         ["CYB", "PTJ", "SRB", "KL", "KTN", "SGT", "JHB"])
        S, cut = min_cut(net, f, s)
        self.assertEqual(sorted(net.names[v] for v in S), ["CYB", "MLK", "PTJ", "SRB"])
        self.assertEqual(sorted(f"{net.names[net.edges[i][0]]}->{net.names[net.edges[i][1]]}" for i in cut),
                         ["CYB->KL", "MLK->JHB"])
        self.assertEqual(ford_fulkerson(net, s, t, dfs_path)[0], 8)


if __name__ == "__main__":
    unittest.main()
