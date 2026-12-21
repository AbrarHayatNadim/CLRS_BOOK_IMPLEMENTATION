import math
import random
import unittest
from pathlib import Path

from hopcroft_karp import hopcroft_karp, load


def brute_max_matching(nl, pairs):
    adj = [sorted({r for l2, r in pairs if l2 == l}) for l in range(nl)]

    def best(l, used):
        if l == nl:
            return 0
        b = best(l + 1, used)
        for r in adj[l]:
            if r not in used:
                b = max(b, 1 + best(l + 1, used | {r}))
        return b
    return best(0, frozenset())


class HopcroftKarpTests(unittest.TestCase):
    def run_checked(self, nl, nr, pairs):
        E = set(pairs)
        mate_l, mate_r = [-1] * nl, [-1] * nr

        def hook(event, info, ml, mr):
            if event == "layers":
                paths, layer_l, layer_r, q = info
                seen = set()
                for p in paths:
                    self.assertEqual(len(p) - 1, q, "every path in a phase is a shortest augmenting path")
                    self.assertEqual(ml[p[0]], -1, "starts at a free student")
                    self.assertEqual(mr[p[-1]], -1, "ends at a free project")
                    for k in range(0, len(p), 2):
                        self.assertIn((p[k], p[k + 1]), E)
                        self.assertNotEqual(ml[p[k]], p[k + 1], "odd edges are unmatched")
                        if k + 2 < len(p):
                            self.assertEqual(mr[p[k + 1]], p[k + 2], "even edges are matched")
                        for v in (("L", p[k]), ("R", p[k + 1])):
                            self.assertNotIn(v, seen, "paths are vertex-disjoint")
                            seen.add(v)

        M, phases = hopcroft_karp(nl, nr, pairs, on_step=hook)
        self.assertEqual(len({l for l, _ in M}), len(M))
        self.assertEqual(len({r for _, r in M}), len(M))
        self.assertTrue(set(M) <= E)
        lens = [len(ph[0]) - 1 for ph in phases]
        self.assertEqual(lens, sorted(set(lens)), "shortest length strictly increases each phase")
        self.assertEqual(sum(len(ph) for ph in phases), len(M), "each path adds one edge to M")
        return M, phases

    def test_edges(self):
        self.assertEqual(hopcroft_karp(0, 0, [])[0], [])
        self.assertEqual(hopcroft_karp(2, 2, [])[0], [])
        self.assertEqual(hopcroft_karp(1, 1, [(0, 0)])[0], [(0, 0)])
        self.assertEqual(len(hopcroft_karp(3, 1, [(0, 0), (1, 0), (2, 0)])[0]), 1)
        self.assertEqual(len(hopcroft_karp(2, 2, [(0, 0), (0, 0), (1, 0), (1, 1)])[0]), 2)  # duplicate pair

    def test_random_vs_brute_force(self):
        rng = random.Random(3)
        for trial in range(400):
            nl, nr = rng.randint(0, 7), rng.randint(0, 7)
            p = rng.choice([0.15, 0.3, 0.5, 0.8])
            pairs = [(l, r) for l in range(nl) for r in range(nr) if rng.random() < p]
            rng.shuffle(pairs)
            M, phases = self.run_checked(nl, nr, pairs)
            self.assertEqual(len(M), brute_max_matching(nl, pairs))
            self.assertLessEqual(len(phases), 2 * math.isqrt(nl + nr) + 2, "O(sqrt V) phases")

    def test_long_chain(self):
        # A chain that forces ever longer augmenting paths.
        n = 6
        pairs = [(i, i) for i in range(n)] + [(i + 1, i) for i in range(n - 1)]
        M, _ = self.run_checked(n, n, pairs)
        self.assertEqual(len(M), n)

    def test_applications(self):
        inst = load(Path(__file__).resolve().parents[1] / "data" / "applications.csv")
        M, phases = self.run_checked(len(inst.students), len(inst.projects), inst.pairs)
        self.assertEqual([(inst.students[l], inst.projects[r]) for l, r in M],
                         [("Aisyah", "P2"), ("Boon", "P4"), ("Chandra", "P3"), ("Daniel", "P6"), ("Farah", "P1"),
                          ("Hafiz", "P5")])
        self.assertEqual([len(ph) for ph in phases], [3, 2, 1])
        self.assertEqual([len(ph[0]) - 1 for ph in phases], [1, 3, 5])


if __name__ == "__main__":
    unittest.main()
