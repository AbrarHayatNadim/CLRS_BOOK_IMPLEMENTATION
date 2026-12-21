import io
import random
import unittest
from contextlib import redirect_stdout
from itertools import permutations

from move_to_front import best_static, inversions, main, move_to_front, offline_opt, static_cost


def brute_opt(L0, req):
    """Exhaustive search over every rearrangement before and after each request."""
    perms = list(permutations(L0))

    def go(t, L):
        if t == len(req):
            return 0
        acc = L.index(req[t]) + 1
        return acc + min(inversions(L, M) + go(t + 1, M) for M in perms)
    return min(inversions(tuple(L0), M) + go(0, M) for M in perms) if req else 0


class MoveToFrontTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(move_to_front(["a"], [])[:2], (0, 0))
        self.assertEqual(move_to_front(["a"], ["a", "a"])[:2], (2, 0))
        self.assertEqual(offline_opt(["a", "b"], [])[0], 0)
        self.assertEqual(move_to_front(["a", "b", "c"], ["c"])[2], [["c", "a", "b"]])

    def test_mtf_cost_is_2i_minus_1(self):
        rng = random.Random(4)
        L0 = list("abcdef")
        req = [rng.choice(L0) for _ in range(40)]
        ranks = []
        access, swaps, _ = move_to_front(L0, req, on_step=lambda t, x, r, b, a: ranks.append(r))
        self.assertEqual(access + swaps, sum(2 * r - 1 for r in ranks))

    def test_inversions(self):
        self.assertEqual(inversions("abc", "abc"), 0)
        self.assertEqual(inversions("abc", "cba"), 3)
        self.assertEqual(inversions("abcd", "bacd"), 1)

    def test_opt_against_brute_force(self):
        rng = random.Random(9)
        for _ in range(25):
            L0 = list("xyz")
            req = [rng.choice(L0) for _ in range(rng.randint(0, 4))]
            self.assertEqual(offline_opt(L0, req)[0], brute_opt(L0, req), req)

    def test_competitive_ratio_and_potential(self):
        rng = random.Random(27)
        for _ in range(80):
            L0 = list("abcd")
            req = [rng.choice(L0 + ["a", "a"]) for _ in range(rng.randint(1, 10))]
            access, swaps, hist = move_to_front(L0, req)
            opt, lists = offline_opt(L0, req)
            self.assertLessEqual(access + swaps, 4 * opt)                 # CLRS: MTF is 4-competitive
            self.assertLessEqual(opt, best_static(L0, req)[0])
            self.assertLessEqual(best_static(L0, req)[0], static_cost(L0, req))
            # replay OPT's schedule and check the amortised inequality step by step, Phi = 2 * inversions
            cost_check = inversions(L0, lists[0])
            phi = 2 * inversions(L0, lists[0])
            self.assertLessEqual(phi, 4 * inversions(L0, lists[0]))
            mtf_before = list(L0)
            for t, x in enumerate(req):
                c_opt = lists[t].index(x) + 1 + inversions(lists[t], lists[t + 1])
                cost_check += c_opt
                r = mtf_before.index(x) + 1
                new_phi = 2 * inversions(hist[t], lists[t + 1])
                self.assertLessEqual((2 * r - 1) + new_phi - phi, 4 * c_opt)
                phi, mtf_before = new_phi, hist[t]
            self.assertEqual(cost_check, opt)

    def test_real_world_output(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        t = out.getvalue()
        self.assertIn("MOVE-TO-FRONT: cost 36 (access 24 + transpositions 12); final list Family, Car loan, TNB, "
                      "Landlord, Unifi", t)
        self.assertIn("Static initial list: cost 51", t)
        self.assertIn("cost 27 including 7 setup swaps", t)
        self.assertIn("Offline optimum: cost 24; MTF / OPT = 1.500", t)


if __name__ == "__main__":
    unittest.main()
