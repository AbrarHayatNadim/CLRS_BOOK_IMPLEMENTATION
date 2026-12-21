import functools
import random
import unittest
from pathlib import Path

from huffman import codes, cost, decode, encode, fixed_bits, huffman, load


@functools.lru_cache(maxsize=None)
def best_merge_cost(ms):
    """Brute force: the cost of a code tree equals the sum of its internal nodes' weights,
    and every full binary tree arises from some sequence of pairwise merges. Try them all."""
    if len(ms) <= 1:
        return 0
    best = None
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            rest = list(ms[:i] + ms[i + 1:j] + ms[j + 1:]) + [ms[i] + ms[j]]
            c = ms[i] + ms[j] + best_merge_cost(tuple(sorted(rest)))
            best = c if best is None else min(best, c)
    return best


def prefix_free(table):
    words = list(table.values())
    return not any(a != b and b.startswith(a) for a in words for b in words)


class HuffmanTests(unittest.TestCase):
    def test_edges(self):
        self.assertIsNone(huffman([]))
        self.assertEqual(codes(huffman([("x", 7)])), {"x": "0"})
        self.assertEqual(codes(huffman([("x", 1), ("y", 1)])), {"x": "0", "y": "1"})
        r = huffman([("x", 4)])
        self.assertEqual(decode(encode("xxx", codes(r)), r), list("xxx"))

    def test_clrs_figure(self):
        # CLRS Figure 15.6 frequencies (thousands): our tie rule reproduces the book's code words
        C = [("a", 45), ("b", 13), ("c", 12), ("d", 16), ("e", 9), ("f", 5)]
        t = codes(huffman(C))
        self.assertEqual(t, {"a": "0", "b": "101", "c": "100", "d": "111", "e": "1101", "f": "1100"})
        self.assertEqual(cost(C, t), 224)

    def test_deterministic_ties(self):
        C = [(s, 1) for s in "abcd"]
        self.assertEqual(codes(huffman(C)), {"a": "00", "b": "01", "c": "10", "d": "11"})

    def test_optimal_vs_brute_force(self):
        rng = random.Random(153)
        for _ in range(250):
            n = rng.randint(1, 6)
            C = [(chr(97 + k), rng.randint(1, 20)) for k in range(n)]
            t = codes(huffman(C))
            self.assertTrue(prefix_free(t))
            self.assertEqual(sum(2 ** -len(w) for w in t.values()), 1.0 if n > 1 else 0.5)   # full tree
            self.assertEqual(cost(C, t), best_merge_cost(tuple(sorted(f for _, f in C))) if n > 1 else sum(f for _, f in C))

    def test_roundtrip(self):
        rng = random.Random(7)
        for _ in range(50):
            C = [(chr(97 + k), rng.randint(1, 30)) for k in range(rng.randint(2, 12))]
            root = huffman(C)
            text = [rng.choice(C)[0] for _ in range(rng.randint(0, 60))]
            self.assertEqual(decode(encode(text, codes(root)), root), text)

    def test_gateway_log(self):
        rows = load(Path(__file__).resolve().parents[1] / "data" / "gateway_status.csv")
        C = [(s, c) for s, _, c in rows]
        t = codes(huffman(C))
        self.assertEqual(t, {"A": "1", "D": "010", "P": "000", "R": "0110", "T": "001", "F": "01111", "C": "01110"})
        self.assertEqual((cost(C, t), fixed_bits(C)), (218, 300))
        self.assertEqual(cost(C, t), best_merge_cost(tuple(sorted(c for _, c in C))))


if __name__ == "__main__":
    unittest.main()
