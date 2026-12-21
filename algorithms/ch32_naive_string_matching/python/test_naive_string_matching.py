import random
import unittest
from pathlib import Path

from naive_string_matching import Stats, load, naive_string_matcher


def brute(T, P):
    """Reference: every shift found by repeated str.find (overlaps included)."""
    out, i = [], T.find(P)
    while i != -1:
        out.append(i)
        i = T.find(P, i + 1)
    return out


class NaiveTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(naive_string_matcher("", "A"), [])
        self.assertEqual(naive_string_matcher("A", "A"), [0])
        self.assertEqual(naive_string_matcher("AB", "ABC"), [])
        self.assertEqual(naive_string_matcher("ABC", ""), [0, 1, 2, 3])
        self.assertEqual(naive_string_matcher("AAAA", "AA"), [0, 1, 2])   # overlapping

    def test_random_vs_find(self):
        rng = random.Random(32)
        for _ in range(400):
            sigma = rng.choice(["ab", "abc", "acgt"])
            T = "".join(rng.choice(sigma) for _ in range(rng.randint(0, 30)))
            P = "".join(rng.choice(sigma) for _ in range(rng.randint(1, 4)))
            self.assertEqual(naive_string_matcher(T, P), brute(T, P))

    def test_worst_case_comparisons(self):
        st = Stats()                                   # a^n vs a^(m-1)b: (n-m+1)*m comparisons
        naive_string_matcher("a" * 12, "aaab", st)
        self.assertEqual(st.comparisons, (12 - 4 + 1) * 4)

    def test_transactions(self):
        kw, rows = load(Path(__file__).resolve().parents[1] / "data")
        st = Stats()
        res = {t: naive_string_matcher(d, kw, st) for t, d in rows}
        self.assertEqual({t: s for t, s in res.items() if s}, {"TXN02": [7], "TXN04": [6, 11], "TXN05": [5]})
        self.assertEqual(st.comparisons, 87)


if __name__ == "__main__":
    unittest.main()
