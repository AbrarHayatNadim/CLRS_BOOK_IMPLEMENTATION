import random
import unittest
from pathlib import Path

from weighted_majority import GAMMA, load, mistake_bound, weighted_majority

DATA = Path(__file__).resolve().parents[1] / "data" / "klci_calls.csv"


class WeightedMajorityTests(unittest.TestCase):
    def test_bad_gamma(self):
        for g in (0.0, 0.6, -0.1):
            with self.assertRaises(ValueError):
                weighted_majority(["U"], "U", g)

    def test_empty_sequence(self):
        r = weighted_majority(["", ""], "", 0.5)
        self.assertEqual((r.predictions, r.mistakes, r.weights), ("", 0, [1.0, 1.0]))

    def test_single_expert_is_copied(self):
        r = weighted_majority(["UDDU"], "UUDD", 0.3)
        self.assertEqual(r.predictions, "UDDU")
        self.assertEqual(r.mistakes, 2)

    def test_perfect_expert_dominates(self):
        rng = random.Random(3)
        out = "".join(rng.choice("UD") for _ in range(60))
        noise = ["".join(rng.choice("UD") for _ in range(60)) for _ in range(5)]
        r = weighted_majority(noise + [out], out, 0.5)
        self.assertEqual(r.expert_mistakes[-1], 0)
        self.assertLessEqual(r.mistakes, mistake_bound(0, 6, 0.5))

    def test_weights_and_bound_random(self):
        rng = random.Random(12)
        for _ in range(400):
            n, T = rng.randint(1, 8), rng.randint(0, 120)
            g = rng.choice([0.05, 0.1, 0.25, 0.4, 0.5])
            out = "".join(rng.choice("UD") for _ in range(T))
            calls = []
            for _ in range(n):                       # experts of varying accuracy
                acc = rng.random()
                calls.append("".join(o if rng.random() < acc else ("D" if o == "U" else "U") for o in out))
            r = weighted_majority(calls, out, g)
            for i in range(n):
                self.assertEqual(r.expert_mistakes[i], sum(a != b for a, b in zip(calls[i], out)))
                self.assertAlmostEqual(r.weights[i], (1 - g) ** r.expert_mistakes[i], places=12)
            self.assertLessEqual(r.mistakes, mistake_bound(min(r.expert_mistakes), n, g) + 1e-9)

    def test_klci_calls(self):
        names, calls, out = load(DATA)
        r = weighted_majority(calls, out, GAMMA)
        self.assertEqual(names, ["QUANT", "BANK_A", "BANK_B", "BANK_C"])
        self.assertEqual(r.predictions, "UUUUDDUUDUUDUDU")
        self.assertEqual(r.mistakes, 4)
        self.assertEqual(r.expert_mistakes, [1, 6, 7, 8])
        self.assertEqual([f"{w:.6f}" for w in r.weights], ["0.750000", "0.177979", "0.133484", "0.100113"])
        self.assertEqual(f"{mistake_bound(1, 4, GAMMA):.2f}", "13.59")
        # after day 8 the analysts' combined weight falls below QUANT's and the algorithm stops erring
        self.assertEqual(r.predictions[8:], out[8:])


if __name__ == "__main__":
    unittest.main()
