import random
import unittest
from pathlib import Path

from kmp import Stats, compute_prefix_function, kmp_matcher, load


def brute(T, P):
    """Reference: every shift found by repeated str.find (overlaps included)."""
    out, i = [], T.find(P)
    while i != -1:
        out.append(i)
        i = T.find(P, i + 1)
    return out


def brute_pi(P):
    return [0] + [max(k for k in range(q) if P[:q].endswith(P[:k])) for q in range(1, len(P) + 1)]


class KmpTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(kmp_matcher("", "U"), [])
        self.assertEqual(kmp_matcher("U", "U"), [0])
        self.assertEqual(kmp_matcher("UD", "UDU"), [])
        self.assertEqual(kmp_matcher("UDU", ""), [0, 1, 2, 3])
        self.assertEqual(kmp_matcher("aaaa", "aa"), [0, 1, 2])          # overlapping

    def test_clrs_prefix_function(self):
        self.assertEqual(compute_prefix_function("ababaca")[1:], [0, 0, 1, 2, 3, 0, 1])

    def test_prefix_function_vs_definition(self):
        rng = random.Random(4)
        for _ in range(300):
            P = "".join(rng.choice("ab") for _ in range(rng.randint(1, 12)))
            self.assertEqual(compute_prefix_function(P), brute_pi(P))

    def test_random_vs_find(self):
        rng = random.Random(32)
        for _ in range(500):
            sigma = rng.choice(["ab", "abc", "acgt", "UD"])
            T = "".join(rng.choice(sigma) for _ in range(rng.randint(0, 40)))
            P = "".join(rng.choice(sigma) for _ in range(rng.randint(1, 6)))
            st = Stats()
            pi = compute_prefix_function(P)
            self.assertEqual(kmp_matcher(T, P, st, pi=pi), brute(T, P))
            self.assertLessEqual(st.fallbacks, len(T))                   # amortized: q rises at most n times

    def test_link_log(self):
        P, polls = load(Path(__file__).resolve().parents[1] / "data")
        T = "".join(s for _, s in polls)
        st = Stats()
        pi = compute_prefix_function(P, st)
        self.assertEqual(pi[1:], [0, 0, 1, 2, 3])
        shifts = kmp_matcher(T, P, st, pi=pi)
        self.assertEqual(shifts, [1, 3, 9])
        self.assertEqual([polls[s + 4][0] for s in shifts], ["10:05", "10:07", "10:13"])
        self.assertEqual((st.comparisons, st.fallbacks), (42, 10))


if __name__ == "__main__":
    unittest.main()
