import io
import random
import unittest
from contextlib import redirect_stdout
from fractions import Fraction

from online_caching import Lcg, furthest_in_future, harmonic, k_phases, lru, main, randomized_marking


def brute_opt(req, k):
    """Fewest misses over every possible eviction choice (exhaustive)."""
    def go(i, cache):
        if i == len(req):
            return 0
        b = req[i]
        if b in cache:
            return go(i + 1, cache)
        if len(cache) < k:
            return 1 + go(i + 1, cache | {b})
        return 1 + min(go(i + 1, (cache - {v}) | {b}) for v in cache)
    return go(0, frozenset())


class OnlineCachingTests(unittest.TestCase):
    def test_edges(self):
        for f in (lambda r, k: lru(r, k), lambda r, k: randomized_marking(r, k, 1), furthest_in_future):
            self.assertEqual(f([], 2).misses, 0)
            self.assertEqual(f(["a", "a", "a"], 1).misses, 1)
            self.assertEqual(f(list("abcabc"), 3).misses, 3)             # everything fits: compulsory misses only
            with self.assertRaises(ValueError):
                f(["a"], 0)

    def test_lru_evicts_least_recent(self):
        out = []
        lru(list("abcad"), 3, on_step=lambda i, e, j, v, s, x: out.append(v))
        self.assertEqual(out[-1], "b")                                   # a was used again; b is least recent

    def test_furthest_in_future_is_optimal(self):
        rng = random.Random(3)
        for _ in range(150):
            k = rng.randint(1, 3)
            req = [rng.choice("abcde") for _ in range(rng.randint(0, 10))]
            self.assertEqual(furthest_in_future(req, k).misses, brute_opt(req, k), (req, k))

    def test_competitive_bounds_on_random_sequences(self):
        rng = random.Random(27)
        for _ in range(120):
            k = rng.randint(1, 5)
            req = [rng.choice("abcdefg"[:k + rng.randint(1, 3)]) for _ in range(rng.randint(1, 40))]
            opt = furthest_in_future(req, k).misses
            phases = k_phases(req, k)
            self.assertLessEqual(lru(req, k).misses, k * opt)              # LRU is k-competitive
            self.assertLessEqual(lru(req, k).misses, k * phases)
            runs = [randomized_marking(req, k, s) for s in range(1, 61)]
            for r in runs:
                self.assertEqual(r.phases, phases)                         # marking phases = k-phases
                self.assertLessEqual(r.misses, k * phases)                 # any marking algorithm: <= k per phase
                self.assertGreaterEqual(r.misses, opt)
            mean = Fraction(sum(r.misses for r in runs), len(runs))
            self.assertLessEqual(mean, 2 * harmonic(k) * opt)              # expected misses <= 2 H_k OPT

    def test_lru_worst_case_cycle(self):
        req = list("abcd") * 5
        self.assertEqual(lru(req, 3).misses, 20)                          # a cycle of k + 1 pages: every request misses
        self.assertEqual(furthest_in_future(req, 3).misses, 3 + 6)

    def test_marking_is_seeded_and_reproducible(self):
        req = list("abcdabcdeabc")
        self.assertEqual(randomized_marking(req, 3, 5).outcome, randomized_marking(req, 3, 5).outcome)
        g = Lcg(1)
        self.assertEqual([g.next() for _ in range(3)], [908834774, 1093944153, 1392341196])

    def test_harmonic(self):
        self.assertEqual(harmonic(3), Fraction(11, 6))

    def test_real_world_output(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        t = out.getvalue()
        self.assertIn("16 requests, cache of 3 pages, 6 phases", t)
        self.assertIn("Furthest-in-future (offline optimum): 8 misses", t)
        self.assertIn("LRU: 16 misses, ratio 2.000", t)
        self.assertIn("RANDOMIZED-MARKING, seed 2021: 12 misses in 6 phases, ratio 1.500", t)
        self.assertIn("mean over seeds 1..1000: 12.239 misses, ratio 1.530 (guarantee 2H_k = 3.667)", t)


if __name__ == "__main__":
    unittest.main()
