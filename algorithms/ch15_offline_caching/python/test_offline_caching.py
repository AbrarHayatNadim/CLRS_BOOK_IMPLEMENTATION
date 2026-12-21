import functools
import random
import unittest
from pathlib import Path

from offline_caching import CACHE_SLOTS, furthest_in_future, load, lru, next_use_table, _simulate


def optimal_misses(req, k):
    """Brute force: try every possible eviction at every miss (memoised on position and cache contents)."""
    @functools.lru_cache(maxsize=None)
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


def fifo(req, k):
    order = {}
    def choose(i, slots):
        return min(range(len(slots)), key=lambda j: order[slots[j]])
    def hook(event, i, j, victim, slots):
        if event != "hit":
            order[req[i]] = i
    return _simulate(req, k, choose, hook)


def random_policy(req, k, rng):
    return _simulate(req, k, lambda i, slots: rng.randrange(len(slots)), None)


class OfflineCachingTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(furthest_in_future([], 2).misses, 0)
        self.assertEqual(furthest_in_future(["a"], 1).misses, 1)
        r = furthest_in_future(["a", "a", "a"], 1)
        self.assertEqual((r.misses, r.hits), (1, 2))
        self.assertEqual(furthest_in_future(list("abcabc"), 3).misses, 3)       # everything fits
        with self.assertRaises(ValueError):
            furthest_in_future(["a"], 0)
        self.assertEqual(next_use_table(list("abab")), [2, 3, float("inf"), float("inf")])

    def test_never_again_evicted_first(self):
        r = furthest_in_future(list("abcdab"), 3)          # c is never requested again
        self.assertEqual(r.evicted[3], "c")

    def test_lru_cyclic_worst_case(self):
        req = list("abcd") * 4
        self.assertEqual(lru(req, 3).misses, 16)           # LRU misses every request on a k+1 cycle
        self.assertEqual(furthest_in_future(req, 3).misses, optimal_misses(req, 3))

    def test_optimal_vs_brute_force_and_other_policies(self):
        rng = random.Random(154)
        for _ in range(300):
            k = rng.randint(1, 3)
            req = [rng.choice("abcde"[:rng.randint(1, 5)]) for _ in range(rng.randint(0, 12))]
            f = furthest_in_future(req, k)
            self.assertEqual(f.misses, optimal_misses(req, k))
            self.assertEqual(f.misses + f.hits, len(req))
            self.assertLessEqual(f.misses, lru(req, k).misses)
            self.assertLessEqual(f.misses, fifo(req, k).misses)
            self.assertLessEqual(f.misses, random_policy(req, k, rng).misses)

    def test_fx_trace(self):
        req = load(Path(__file__).resolve().parents[1] / "data" / "fx_requests.csv")
        f, l = furthest_in_future(req, CACHE_SLOTS), lru(req, CACHE_SLOTS)
        self.assertEqual((f.misses, f.hits), (7, 7))
        self.assertEqual((l.misses, l.hits), (13, 1))
        self.assertEqual([e for e in f.evicted if e], ["USD", "EUR", "SGD", "JPY"])
        self.assertEqual(f.misses, optimal_misses(req, CACHE_SLOTS))


if __name__ == "__main__":
    unittest.main()
