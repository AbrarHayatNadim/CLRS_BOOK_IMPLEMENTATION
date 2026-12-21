import random
import unittest
from itertools import permutations
from pathlib import Path

from gale_shapley import blocking_pairs, gale_shapley, load


def stable_matchings(pp, pr):
    n = len(pp)
    return [list(m) for m in permutations(range(n)) if not blocking_pairs(pp, pr, list(m))]


class GaleShapleyTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(gale_shapley([], []), ([], 0))
        self.assertEqual(gale_shapley([[0]], [[0]]), ([0], 1))
        # everyone has the same list: proposers are served in the receivers' order
        pp = [[0, 1, 2]] * 3
        pr = [[2, 1, 0]] * 3
        partner, k = gale_shapley(pp, pr)
        self.assertEqual(partner, [2, 1, 0])
        self.assertFalse(blocking_pairs(pp, pr, partner))

    def test_random_stable_and_optimal(self):
        rng = random.Random(4)
        for trial in range(300):
            n = rng.randint(1, 6)
            pp = [rng.sample(range(n), n) for _ in range(n)]
            pr = [rng.sample(range(n), n) for _ in range(n)]
            partner, k = gale_shapley(pp, pr)
            self.assertEqual(sorted(partner), list(range(n)), "perfect matching")
            self.assertEqual(blocking_pairs(pp, pr, partner), [], "no blocking pair")
            self.assertLessEqual(k, n * n, "at most n^2 proposals")
            stable = stable_matchings(pp, pr)
            self.assertIn(partner, stable)
            for p in range(n):                  # proposer-optimal: best partner over all stable matchings
                self.assertEqual(pp[p].index(partner[p]), min(pp[p].index(m[p]) for m in stable))
            inv = {h: p for p, h in enumerate(partner)}
            for h in range(n):                  # receiver-pessimal: worst partner over all stable matchings
                worst = max(pr[h].index(m.index(h)) for m in stable)
                self.assertEqual(pr[h].index(inv[h]), worst)

    def test_order_independent(self):
        # Shuffling the proposers' numbering does not change who gets whom.
        rng = random.Random(9)
        for _ in range(100):
            n = rng.randint(2, 6)
            pp = [rng.sample(range(n), n) for _ in range(n)]
            pr = [rng.sample(range(n), n) for _ in range(n)]
            perm = rng.sample(range(n), n)                      # new id of proposer p is perm[p]
            pp2 = [None] * n
            for p in range(n):
                pp2[perm[p]] = pp[p]
            pr2 = [[perm[p] for p in lst] for lst in pr]
            a, _ = gale_shapley(pp, pr)
            b, _ = gale_shapley(pp2, pr2)
            self.assertEqual([b[perm[p]] for p in range(n)], a)

    def test_residents(self):
        inst = load(Path(__file__).resolve().parents[1] / "data" / "preferences.csv")
        partner, k = gale_shapley(inst.pref_res, inst.pref_hosp)
        self.assertEqual([inst.hospitals[h] for h in partner], ["HKL", "HSA", "HPP", "HQE", "HUSM"])
        self.assertEqual(k, 10)
        events = []
        gale_shapley(inst.pref_res, inst.pref_hosp, lambda e, p, h, o: events.append(e))
        self.assertEqual((events.count("switch"), events.count("reject")), (3, 2))
        hosp_opt, _ = gale_shapley(inst.pref_hosp, inst.pref_res)   # hospitals propose instead
        self.assertEqual([inst.residents[r] for r in hosp_opt], ["Ben", "Eliza", "Chong", "Dinesh", "Amira"])


if __name__ == "__main__":
    unittest.main()
