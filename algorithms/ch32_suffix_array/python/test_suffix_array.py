import random
import unittest
from pathlib import Path

from suffix_array import Stats, compute_lcp, compute_suffix_array, find_occurrences, load, longest_repeat


def brute_sa(T):
    """Reference: sort the suffixes themselves."""
    return [i for _, i in sorted((T[i:], i) for i in range(len(T)))]


def brute_lcp(T, SA):
    out = [0] * len(SA)
    for k in range(1, len(SA)):
        a, b, l = T[SA[k - 1]:], T[SA[k]:], 0
        while l < min(len(a), len(b)) and a[l] == b[l]:
            l += 1
        out[k] = l
    return out


def brute_find(T, P):
    out, i = [], T.find(P)
    while i != -1:
        out.append(i)
        i = T.find(P, i + 1)
    return out


class SuffixArrayTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(compute_suffix_array(""), [])
        self.assertEqual(compute_suffix_array("A"), [0])
        self.assertEqual(compute_suffix_array("AAAA"), [3, 2, 1, 0])
        self.assertEqual(compute_lcp("AAAA", [3, 2, 1, 0]), [0, 1, 2, 3])
        self.assertEqual(longest_repeat("ACGT", [0, 1, 2, 3], [0, 0, 0, 0]), ("", []))

    def test_banana(self):
        SA = compute_suffix_array("banana")
        self.assertEqual(SA, [5, 3, 1, 0, 4, 2])
        self.assertEqual(compute_lcp("banana", SA), [0, 1, 3, 0, 0, 2])
        self.assertEqual(longest_repeat("banana", SA, compute_lcp("banana", SA)), ("ana", [1, 3]))

    def test_random_vs_sorted_suffixes(self):
        rng = random.Random(32)
        for _ in range(400):
            sigma = rng.choice(["ab", "abc", "ACGT"])
            T = "".join(rng.choice(sigma) for _ in range(rng.randint(1, 40)))
            SA = compute_suffix_array(T)
            self.assertEqual(SA, brute_sa(T))
            lcp = compute_lcp(T, SA)
            self.assertEqual(lcp, brute_lcp(T, SA))
            P = "".join(rng.choice(sigma) for _ in range(rng.randint(1, 3)))
            self.assertEqual(find_occurrences(T, SA, P), brute_find(T, P))     # overlapping included

    def test_lcp_linear(self):
        rng = random.Random(7)
        for n in (10, 50, 200):
            T = "".join(rng.choice("ab") for _ in range(n))
            st = Stats()
            compute_lcp(T, compute_suffix_array(T), st)
            self.assertLessEqual(st.lcp_comparisons, 3 * n)                 # l rises at most 2n times in total

    def test_dna_read(self):
        cfg = load(Path(__file__).resolve().parents[1] / "data" / "dna_read.txt")
        T = cfg["read"]
        st = Stats()
        SA = compute_suffix_array(T, st)
        lcp = compute_lcp(T, SA, st)
        self.assertEqual(SA, [11, 7, 0, 6, 8, 1, 5, 9, 2, 10, 4, 3])
        self.assertEqual(lcp, [0, 1, 4, 0, 1, 3, 0, 1, 2, 0, 1, 1])
        self.assertEqual(longest_repeat(T, SA, lcp), ("ACGT", [0, 7]))
        self.assertEqual(find_occurrences(T, SA, cfg["motif"]), [1, 8])
        self.assertEqual((st.rounds, st.lcp_comparisons), (4, 18))


if __name__ == "__main__":
    unittest.main()
