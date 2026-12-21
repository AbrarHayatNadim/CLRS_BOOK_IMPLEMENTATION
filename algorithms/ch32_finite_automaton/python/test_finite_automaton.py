import random
import unittest
from pathlib import Path

from finite_automaton import Stats, compute_transition_function, finite_automaton_matcher, load, match


def brute(T, P):
    """Reference: every shift found by repeated str.find (overlaps included)."""
    out, i = [], T.find(P)
    while i != -1:
        out.append(i)
        i = T.find(P, i + 1)
    return out


class FiniteAutomatonTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(match("", "a", "ab"), [])
        self.assertEqual(match("a", "a", "ab"), [0])
        self.assertEqual(match("ab", "aba", "ab"), [])
        self.assertEqual(match("aaaa", "aa", "ab"), [0, 1, 2])            # overlapping
        self.assertEqual(match("abababa", "aba", "ab"), [0, 2, 4])

    def test_clrs_example_automaton(self):
        d = compute_transition_function("ababaca", "abc")           # the textbook's automaton
        self.assertEqual([d[q]["a"] for q in range(8)], [1, 1, 3, 1, 5, 1, 7, 1])
        self.assertEqual(d[7]["b"], 2)
        self.assertEqual(d[5]["c"], 6)

    def test_delta_definition(self):
        P, sigma = "abaab", "ab"                                    # delta(q, a) = sigma(P_q a)
        d = compute_transition_function(P, sigma)
        for q in range(len(P) + 1):
            for a in sigma:
                w = P[:q] + a
                self.assertEqual(d[q][a], max(k for k in range(len(P) + 1) if w.endswith(P[:k])))

    def test_random_vs_find(self):
        rng = random.Random(32)
        for _ in range(400):
            sigma = rng.choice(["ab", "abc", "acgt"])
            T = "".join(rng.choice(sigma) for _ in range(rng.randint(0, 30)))
            P = "".join(rng.choice(sigma) for _ in range(rng.randint(1, 5)))
            self.assertEqual(match(T, P, sigma), brute(T, P))

    def test_auth_log(self):
        sigma, P, events = load(Path(__file__).resolve().parents[1] / "data")
        T = "".join(e for _, e in events)
        st = Stats()
        d = compute_transition_function(P, sigma, st)
        self.assertEqual(d[3], {"F": 3, "S": 4, "L": 0})
        self.assertEqual(d[4]["F"], 1)
        shifts = finite_automaton_matcher(T, d, len(P), st)
        self.assertEqual(shifts, [5, 10])
        self.assertEqual([events[s + 3][0] for s in shifts], ["09:04", "13:12"])
        self.assertEqual((st.suffix_checks, st.transitions), (43, 15))


if __name__ == "__main__":
    unittest.main()
