import random
import unittest
from collections import deque
from itertools import combinations
from pathlib import Path

from ford_fulkerson import ford_fulkerson, load, make_network, min_cut, path_vertices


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
    n = len(net.names)
    others = [v for v in range(n) if v not in (s, t)]
    best = None
    for k in range(len(others) + 1):
        for extra in combinations(others, k):
            S = {s, *extra}
            c = sum(cap for u, v, cap in net.edges if u in S and v not in S)
            best = c if best is None else min(best, c)
    return best


def bfs_maxflow(net, s, t):
    """Independent Edmonds-Karp on a capacity matrix, as a reference."""
    n = len(net.names)
    cap = [[0] * n for _ in range(n)]
    for u, v, c in net.edges:
        cap[u][v] += c
    total = 0
    while True:
        par = [-1] * n
        par[s] = s
        q = deque([s])
        while q and par[t] == -1:
            u = q.popleft()
            for v in range(n):
                if par[v] == -1 and cap[u][v] > 0:
                    par[v] = u
                    q.append(v)
        if par[t] == -1:
            return total
        b, v = float("inf"), t
        while v != s:
            b = min(b, cap[par[v]][v])
            v = par[v]
        v = t
        while v != s:
            cap[par[v]][v] -= b
            cap[v][par[v]] += b
            v = par[v]
        total += b


def check_flow(tc, net, f, s, t, value):
    n = len(net.names)
    for i, (u, v, c) in enumerate(net.edges):
        tc.assertTrue(0 <= f[i] <= c, "capacity constraint")
    for x in range(n):
        if x in (s, t):
            continue
        inflow = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if v == x)
        out = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if u == x)
        tc.assertEqual(inflow, out, "flow conservation")
    into_t = sum(f[i] for i, (u, v, _) in enumerate(net.edges) if v == t) - \
        sum(f[i] for i, (u, v, _) in enumerate(net.edges) if u == t)
    tc.assertEqual(into_t, value)


class FordFulkersonTests(unittest.TestCase):
    def test_edges(self):
        net = make_network(["s", "t"], [])
        self.assertEqual(ford_fulkerson(net, 0, 1)[0], 0)
        net = make_network(["s", "t"], [(0, 1, 5)])
        self.assertEqual(ford_fulkerson(net, 0, 1)[0], 5)
        net = make_network(["s", "a", "t"], [(0, 1, 3), (1, 2, 0)])
        self.assertEqual(ford_fulkerson(net, 0, 2)[0], 0)
        with self.assertRaises(ValueError):
            make_network(["a", "b"], [(0, 1, 1), (1, 0, 1)])     # antiparallel, as CLRS forbids

    def test_needs_reverse_arc(self):
        # DFS first takes s->a->b->t; the second path must cancel flow on a->b.
        net = make_network(["s", "a", "b", "t"], [(0, 1, 1), (1, 2, 1), (0, 2, 1), (1, 3, 1), (2, 3, 1)])
        value, f, aug = ford_fulkerson(net, 0, 3)
        self.assertEqual(value, 2)
        self.assertEqual(f[1], 0)
        self.assertTrue(any(d < 0 for p, _ in aug for _, d in p))

    def test_random_vs_min_cut_and_reference(self):
        rng = random.Random(7)
        for trial in range(300):
            n = rng.randint(2, 9)
            net = random_network(rng, n)
            s, t = 0, n - 1
            value, f, aug = ford_fulkerson(net, s, t)
            check_flow(self, net, f, s, t, value)
            self.assertEqual(value, brute_min_cut(net, s, t), "max-flow min-cut theorem")
            self.assertEqual(value, bfs_maxflow(net, s, t), "agrees with Edmonds-Karp")
            S, cut = min_cut(net, f, s)
            self.assertNotIn(t, S)
            self.assertEqual(sum(net.edges[i][2] for i in cut), value, "residual cut is a minimum cut")
            for i, (u, v, c) in enumerate(net.edges):
                if u in S and v not in S:
                    self.assertEqual(f[i], c)                # cut edges are saturated
                if v in S and u not in S:
                    self.assertEqual(f[i], 0)                # edges back into S carry nothing
            self.assertEqual(sum(cf for _, cf in aug), value)
            self.assertTrue(all(cf > 0 for _, cf in aug))

    def test_supply_network(self):
        net = load(Path(__file__).resolve().parents[1] / "data" / "supply_network.csv")
        s, t = net.names.index("PEN"), net.names.index("JB")
        value, f, aug = ford_fulkerson(net, s, t)
        self.assertEqual(value, 16)
        self.assertEqual(len(aug), 6)
        self.assertEqual([cf for _, cf in aug], [4, 6, 1, 2, 2, 1])
        self.assertEqual([net.names[v] for v in path_vertices(net, s, aug[4][0])], ["PEN", "KUA", "SER", "KL", "JB"])
        self.assertEqual(f, [11, 4, 5, 7, 6, 4, 3, 7, 3])
        S, cut = min_cut(net, f, s)
        self.assertEqual(sorted(net.names[v] for v in S), ["IPH", "KUA", "PEN"])
        self.assertEqual(sum(net.edges[i][2] for i in cut), 16)


if __name__ == "__main__":
    unittest.main()
