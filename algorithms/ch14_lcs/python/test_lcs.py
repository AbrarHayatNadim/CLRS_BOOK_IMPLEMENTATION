import itertools
import random
import unittest
from pathlib import Path

from lcs import diff, lcs, lcs_length, load, print_lcs


def is_subsequence(s, t):
    it = iter(t)
    return all(any(x == y for y in it) for x in s)


def brute_force(X, Y):
    """Longest subsequence of X (all 2^m of them, longest first) that is also a subsequence of Y."""
    for r in range(len(X), -1, -1):
        for idx in itertools.combinations(range(len(X)), r):
            s = [X[i] for i in idx]
            if is_subsequence(s, Y):
                return r
    return 0


class LCSTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(lcs("", ""), [])
        self.assertEqual(lcs("ABC", ""), [])
        self.assertEqual(lcs("A", "A"), ["A"])
        self.assertEqual(lcs("AAA", "AA"), ["A", "A"])
        self.assertEqual("".join(lcs("ABCBDAB", "BDCABA")), "BCBA")       # the CLRS example (Figure 14.8)

    def test_against_brute_force(self):
        rng = random.Random(14)
        for _ in range(400):
            X = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9)))
            Y = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9)))
            c, b = lcs_length(X, Y)
            got = print_lcs(b, X, len(X), len(Y))
            want = brute_force(X, Y)
            self.assertEqual(c[len(X)][len(Y)], want)
            self.assertEqual(len(got), want)
            self.assertTrue(is_subsequence(got, X) and is_subsequence(got, Y))

    def test_diff_rebuilds_both_versions(self):
        rng = random.Random(3)
        for _ in range(200):
            X = [rng.choice("abcde") for _ in range(rng.randint(0, 8))]
            Y = [rng.choice("abcde") for _ in range(rng.randint(0, 8))]
            ops = diff(X, Y)
            self.assertEqual([t for op, t in ops if op != "+"], X)          # keep + removed = old version
            self.assertEqual([t for op, t in ops if op != "-"], Y)          # keep + added = new version
            self.assertEqual(sum(op == "=" for op, _ in ops), len(lcs(X, Y)))

    def test_contract(self):
        data = Path(__file__).resolve().parents[1] / "data"
        X, Y = load(data / "contract_v1.txt"), load(data / "contract_v2.txt")
        self.assertEqual(lcs(X, Y), ["Parties", "Term", "Liability", "Law", "Signing"])
        self.assertEqual(" ".join(op + t for op, t in diff(X, Y)),
                         "=Parties +Fees =Term +Privacy -Fees =Liability +Disputes =Law =Signing")


if __name__ == "__main__":
    unittest.main()
