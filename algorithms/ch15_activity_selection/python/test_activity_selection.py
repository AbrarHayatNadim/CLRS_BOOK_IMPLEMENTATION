import itertools
import random
import unittest
from pathlib import Path

from activity_selection import (Activity, greedy_activity_selector, load, recursive_activity_selector,
                                solve, sort_by_finish)


def compatible(acts):
    srt = sorted(acts, key=lambda a: a.start)
    return all(srt[i].finish <= srt[i + 1].start for i in range(len(srt) - 1))


def brute_force_max(acts):
    for r in range(len(acts), 0, -1):
        if any(compatible(c) for c in itertools.combinations(acts, r)):
            return r
    return 0


def random_acts(rng, n):
    out = []
    for i in range(n):
        s = rng.randint(0, 20)
        out.append(Activity(f"a{i}", "x", s, s + rng.randint(1, 6)))
    return out


class ActivitySelectionTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(greedy_activity_selector([], []), [])
        self.assertEqual(recursive_activity_selector([], [], -1, 0), [])
        self.assertEqual(greedy_activity_selector([1], [2]), [0])
        # touching intervals are compatible (half-open), identical ones are not
        self.assertEqual(greedy_activity_selector([0, 2, 4], [2, 4, 6]), [0, 1, 2])
        self.assertEqual(greedy_activity_selector([0, 0, 0], [3, 3, 3]), [0])

    def test_clrs_example(self):
        # the 11-activity example of CLRS Section 15.1, already sorted by finish time
        s = [1, 3, 0, 5, 3, 5, 6, 7, 8, 2, 12]
        f = [4, 5, 6, 7, 9, 9, 10, 11, 12, 14, 16]
        self.assertEqual(greedy_activity_selector(s, f), [0, 3, 7, 10])     # a1, a4, a8, a11
        self.assertEqual(recursive_activity_selector(s, f, -1, len(s)), [0, 3, 7, 10])

    def test_optimal_vs_brute_force(self):
        rng = random.Random(15)
        for trial in range(300):
            acts = random_acts(rng, rng.randint(0, 10))
            srt = sort_by_finish(acts)
            s, f = [a.start for a in srt], [a.finish for a in srt]
            g = greedy_activity_selector(s, f)
            r = recursive_activity_selector(s, f, -1, len(s))
            self.assertEqual(g, r)
            self.assertTrue(compatible([srt[i] for i in g]))
            self.assertEqual(len(g), brute_force_max(acts), f"trial {trial}")

    def test_hook_sees_every_activity(self):
        s, f = [0, 1, 3, 4], [2, 3, 5, 7]
        events = []
        greedy_activity_selector(s, f, on_step=lambda e, m, k: events.append((e, m)))
        self.assertEqual([m for _, m in events], [0, 1, 2, 3])
        self.assertEqual([e for e, _ in events], ["select", "reject", "select", "reject"])

    def test_theatre(self):
        acts = load(Path(__file__).resolve().parents[1] / "data" / "theatre_requests.csv")
        chosen = solve(acts)
        self.assertEqual([a.id for a in chosen], ["R2", "R4", "R7", "R8", "R9"])
        self.assertEqual(sum(a.finish - a.start for a in chosen), 315)
        self.assertEqual(len(chosen), brute_force_max(acts))


if __name__ == "__main__":
    unittest.main()
