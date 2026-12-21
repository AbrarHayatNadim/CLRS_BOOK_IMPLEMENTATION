import math
import random
import unittest
from fractions import Fraction
from pathlib import Path

from greedy_set_cover import covers, greedy_set_cover, harmonic, load, optimal_set_cover


class GreedySetCoverTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(greedy_set_cover(set(), []), [])
        self.assertEqual(greedy_set_cover(set(), [{"a"}]), [])
        self.assertEqual(greedy_set_cover({"a"}, [{"a"}]), [0])
        self.assertEqual(greedy_set_cover({"a", "b"}, [{"a"}, {"a", "b"}, {"a", "b"}]), [1])   # tie: first listed
        with self.assertRaises(ValueError):
            greedy_set_cover({"a", "z"}, [{"a"}])
        with self.assertRaises(ValueError):
            optimal_set_cover({"z"}, [{"a"}])
        self.assertEqual(harmonic(3), Fraction(11, 6))

    def test_random_vs_brute_force(self):
        rng = random.Random(353)
        for trial in range(400):
            nx = rng.randint(1, 10)
            X = set(range(nx))
            F = [{x for x in X if rng.random() < rng.random()} for _ in range(rng.randint(1, 8))]
            missing = X - set().union(*F)
            for x in missing:                                  # make sure a cover exists
                F[rng.randrange(len(F))].add(x)
            C = greedy_set_cover(X, F)
            opt = optimal_set_cover(X, F)
            self.assertTrue(covers(X, F, C))
            self.assertTrue(covers(X, F, opt))
            self.assertEqual(len(C), len(set(C)))
            self.assertLessEqual(len(opt), len(C))
            d = max(len(S) for S in F)
            self.assertLessEqual(len(C), harmonic(d) * len(opt))           # Theorem 35.4
            self.assertLessEqual(len(C), (math.log(nx) + 1) * len(opt) + 1e-9)   # Corollary 35.5
            for mask in range(1 << len(F)):                    # brute force really is minimum
                if bin(mask).count("1") < len(opt):
                    self.assertFalse(covers(X, F, [i for i in range(len(F)) if mask >> i & 1]))

    def test_suppliers(self):
        names, F, parts = load(Path(__file__).resolve().parents[1] / "data" / "suppliers.csv")
        X = set(parts)
        self.assertEqual(len(X), 12)
        C = greedy_set_cover(X, F)
        self.assertEqual([names[i] for i in C], ["Johor Mega Distribution", "Ipoh Electro", "Penang Parts"])
        self.assertEqual([names[i] for i in optimal_set_cover(X, F)], ["Penang Parts", "KL Tech Supply"])
        self.assertEqual(harmonic(7), Fraction(363, 140))


if __name__ == "__main__":
    unittest.main()
