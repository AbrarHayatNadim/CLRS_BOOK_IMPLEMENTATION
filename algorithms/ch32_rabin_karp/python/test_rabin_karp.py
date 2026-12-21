import random
import unittest
from pathlib import Path

from rabin_karp import Stats, load, rabin_karp_matcher


def brute(T, P):
    """Reference: every shift found by repeated str.find (overlaps included)."""
    out, i = [], T.find(P)
    while i != -1:
        out.append(i)
        i = T.find(P, i + 1)
    return out


class RabinKarpTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(rabin_karp_matcher("", "1"), [])
        self.assertEqual(rabin_karp_matcher("7", "7"), [0])
        self.assertEqual(rabin_karp_matcher("12", "123"), [])
        self.assertEqual(rabin_karp_matcher("123", ""), [0, 1, 2, 3])
        self.assertEqual(rabin_karp_matcher("1111", "11"), [0, 1, 2])          # overlapping

    def test_clrs_example(self):
        st = Stats()                                     # the textbook's d = 10, q = 13 example
        self.assertEqual(rabin_karp_matcher("2359023141526739921", "31415", 10, 13, st), [6])
        self.assertEqual(st.spurious, [12])

    def test_random_vs_find(self):
        rng = random.Random(32)
        for _ in range(500):
            sigma = rng.choice(["01", "012", "acgt", "ab"])
            T = "".join(rng.choice(sigma) for _ in range(rng.randint(0, 30)))
            P = "".join(rng.choice(sigma) for _ in range(rng.randint(1, 5)))
            d, q = (10, rng.choice([7, 13, 101])) if sigma[0] == "0" else (256, rng.choice([5, 13, 1000003]))
            st = Stats()
            self.assertEqual(rabin_karp_matcher(T, P, d, q, st), brute(T, P))
            self.assertEqual(st.hash_hits, len(brute(T, P)) + len(st.spurious))   # every valid shift is a hit

    def test_scan(self):
        cfg = load(Path(__file__).resolve().parents[1] / "data" / "reference_scan.txt")
        st = Stats()
        self.assertEqual(rabin_karp_matcher(cfg["text"], cfg["pattern"], 10, 13, st), [8])
        self.assertEqual((st.spurious, st.hash_hits, st.comparisons), ([4, 6], 3, 7))


if __name__ == "__main__":
    unittest.main()
