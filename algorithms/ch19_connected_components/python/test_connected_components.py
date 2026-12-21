import random
import unittest
from collections import deque
from pathlib import Path

from connected_components import connected_components, load


def bfs_labels(n, edges):
    adj = {v: [] for v in range(n)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    label = {}
    for s in range(n):
        if s in label:
            continue
        label[s] = s
        q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in label:
                    label[w] = s
                    q.append(w)
    return label


class ConnectedComponentsTests(unittest.TestCase):
    def test_edges(self):
        cc = connected_components([], [])
        self.assertEqual(cc.groups(), [])
        cc = connected_components(["a"], [])
        self.assertEqual(cc.groups(), [["a"]])
        self.assertTrue(cc.same_component("a", "a"))
        cc = connected_components(["a", "b"], [("a", "a"), ("a", "b"), ("b", "a")])   # self-loop, parallel edge
        self.assertEqual((cc.groups(), cc.unions), ([["a", "b"]], 1))

    def test_random_against_bfs(self):
        rng = random.Random(46)
        for _ in range(200):
            n = rng.randint(1, 30)
            edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 2 * n))]
            seen = []

            def hook(ev, info):
                if ev == "edge":                       # after every edge: compare with BFS on the prefix
                    seen.append((info["u"], info["v"]))
                    lab = bfs_labels(n, seen)
                    ds = info["ds"]
                    for _ in range(4):
                        a, b = rng.randrange(n), rng.randrange(n)
                        self.assertEqual(ds.find_set(a) == ds.find_set(b), lab[a] == lab[b])
            cc = connected_components(range(n), edges, on_step=hook)
            lab = bfs_labels(n, edges)
            for a in range(n):
                for b in range(n):
                    self.assertEqual(cc.same_component(a, b), lab[a] == lab[b])
            k = len(set(lab.values()))
            self.assertEqual(len(cc.groups()), k)
            self.assertEqual(cc.unions, n - k)          # every union removes exactly one component

    def test_fraud_rings(self):
        accounts, edges = load(Path(__file__).resolve().parents[1] / "data" / "device_logins.csv")
        self.assertEqual(len(accounts), 9)
        self.assertEqual(len(edges), 7)
        cc = connected_components(accounts, edges)
        self.assertEqual(cc.groups(), [["A1", "A2", "A3"], ["A4", "A5", "A8"], ["A6", "A7"], ["A9"]])
        self.assertEqual(cc.unions, 5)
        self.assertTrue(cc.same_component("A1", "A3"))
        self.assertFalse(cc.same_component("A2", "A8"))


if __name__ == "__main__":
    unittest.main()
