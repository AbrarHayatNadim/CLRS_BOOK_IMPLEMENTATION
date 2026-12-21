import itertools
import unittest
from fractions import Fraction
from pathlib import Path

from hiring_problem import (LCG, SEED, fixed4, harmonic, hire_assistant, load, randomized_hire_assistant,
                            randomly_permute, simulate)

DATA = Path(__file__).resolve().parents[1] / "data" / "candidates.csv"


class HiringTests(unittest.TestCase):
    def test_lcg_matches_java(self):
        g = LCG(7)
        self.assertEqual([g.randint(0, 9) for _ in range(8)], [8, 1, 3, 3, 5, 9, 4, 4])
        self.assertEqual(g.state, 5940934178883179151)

    def test_edges(self):
        self.assertEqual(hire_assistant([]).hires, 0)
        self.assertEqual(hire_assistant([5]).hired, [0])
        self.assertEqual(hire_assistant([5, 5, 5]).hired, [0])          # equal is not better
        self.assertEqual(hire_assistant([1, 2, 3, 4]).hires, 4)         # worst case: increasing quality
        self.assertEqual(hire_assistant([4, 3, 2, 1]).hires, 1)         # best case

    def test_hires_are_left_to_right_maxima(self):
        for p in itertools.permutations(range(6)):
            want = [i for i in range(6) if p[i] == max(p[:i + 1])]
            self.assertEqual(hire_assistant(p).hired, want)

    def test_expected_hires_is_harmonic_exactly(self):
        # average over all n! orders = H_n exactly (CLRS Lemma 5.2)
        for n in range(1, 8):
            perms = list(itertools.permutations(range(n)))
            avg = Fraction(sum(hire_assistant(p).hires for p in perms), len(perms))
            self.assertEqual(avg, sum(Fraction(1, k) for k in range(1, n + 1)))

    def test_permute_keeps_items(self):
        rng = LCG(3)
        for n in range(10):
            a = list(range(n))
            randomly_permute(a, rng)
            self.assertEqual(sorted(a), list(range(n)))

    def test_simulation_close_to_theory(self):
        total, hist = simulate(8, 10000, LCG(11))
        self.assertAlmostEqual(total / 10000, harmonic(8), delta=0.05)
        self.assertEqual(sum(hist), 10000)

    def test_fixed4(self):
        self.assertEqual(fixed4(27132, 10000), "2.7132")
        self.assertEqual(fixed4(1, 3), "0.3333")
        self.assertEqual(fixed4(2, 3), "0.6667")

    def test_real_data(self):
        cands = load(DATA)
        scores = [s for _, s in cands]
        r = hire_assistant(scores)
        self.assertEqual(r.hires, 6)
        self.assertEqual(r.cost(), 19600)
        rng = LCG(SEED)
        order, rr = randomized_hire_assistant(scores, rng)
        self.assertEqual([cands[k][0] for k in order],
                         ["Gopal", "Farah", "Ben", "Hui Min", "Dina", "Eshan", "Chandra", "Aina"])
        self.assertEqual((rr.hires, rr.cost()), (3, 10600))
        total, hist = simulate(8, 10000, rng)
        self.assertEqual(fixed4(total, 10000), "2.7132")
        self.assertEqual(hist[1:], [1235, 3315, 3226, 1623, 514, 82, 5, 0])


if __name__ == "__main__":
    unittest.main()
