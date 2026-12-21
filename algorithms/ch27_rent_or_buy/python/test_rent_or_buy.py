import io
import random
import unittest
from contextlib import redirect_stdout
from fractions import Fraction

from rent_or_buy import (best_threshold, break_even_day, main, opt_cost, run_break_even, threshold_cost,
                         worst_ratio, worst_ratio_brute)


class RentOrBuyTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(run_break_even(0, 400, 4000), 0)              # no project, no cost
        self.assertEqual(run_break_even(1, 400, 4000), 400)
        self.assertEqual(run_break_even(5, 500, 300), 300)             # buying is cheaper than one day: buy at once
        self.assertEqual(break_even_day(500, 300), 1)
        self.assertEqual(opt_cost(0, 1, 5), 0)

    def test_day_by_day_matches_formula(self):
        for r, B in ((400, 4000), (300, 1000), (7, 50), (10, 10)):
            t = break_even_day(r, B)
            for d in range(0, 4 * t + 3):
                self.assertEqual(run_break_even(d, r, B), threshold_cost(d, t, r, B) if d else 0)

    def test_worst_case_is_at_d_equals_t(self):
        for r, B in ((400, 4000), (300, 1000), (3, 17)):
            for t in range(1, 25):
                self.assertEqual(worst_ratio(t, r, B), worst_ratio_brute(t, r, B, 60), (r, B, t))

    def test_break_even_is_optimal_deterministic(self):
        rng = random.Random(27)
        for _ in range(60):
            r = rng.randint(1, 20)
            B = r * rng.randint(1, 30)                                  # r divides B
            t = break_even_day(r, B)
            self.assertEqual(worst_ratio(t, r, B), 2 - Fraction(r, B))
            # every deterministic threshold is at least (2 - r/B)-competitive: the lower bound
            for u in range(1, 3 * t + 2):
                self.assertGreaterEqual(worst_ratio(u, r, B), 2 - Fraction(r, B))
            self.assertEqual(best_threshold(r, B, 3 * t)[1], 2 - Fraction(r, B))

    def test_ratio_below_two_on_random_demand(self):
        rng = random.Random(1)
        for _ in range(500):
            r, B = rng.randint(1, 50), rng.randint(1, 2000)
            d = rng.randint(1, 300)
            cost, opt = run_break_even(d, r, B), opt_cost(d, r, B)
            self.assertLess(Fraction(cost, opt), 2)
            self.assertGreaterEqual(cost, opt)

    def test_real_world_output(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        t = out.getvalue()
        self.assertIn("BREAK-EVEN buys on day 10; competitive ratio 19/10 = 1.900", t)
        self.assertIn("AML graph analytics (10 days): always rent 4000, buy now 4000, break-even 7600, "
                      "offline OPT 4000, ratio 1.900", t)
        self.assertIn("Total: always rent 30400, buy now 20000, break-even 27600, offline OPT 16800", t)
        self.assertIn("Worst ratio on these projects: always rent 4.000, buy now 3.333, break-even 1.900", t)


if __name__ == "__main__":
    unittest.main()
