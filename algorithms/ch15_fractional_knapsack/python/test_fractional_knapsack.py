import random
import unittest
from fractions import Fraction
from pathlib import Path

from fractional_knapsack import CAPACITY, Item, by_density, fractional_knapsack, load


def lp_brute_force(items, cap):
    """Exact optimum of the fractional knapsack LP by enumerating its vertices:
    some optimal solution takes a set S whole and at most one other item j in part."""
    n, best = len(items), Fraction(0)
    for mask in range(1 << n):
        w = sum(items[i].weight for i in range(n) if mask >> i & 1)
        if w > cap:
            continue
        v = Fraction(sum(items[i].value for i in range(n) if mask >> i & 1))
        best = max(best, v)
        for j in range(n):
            if not mask >> j & 1:
                frac = min(Fraction(1), Fraction(cap - w, items[j].weight))
                best = max(best, v + frac * items[j].value)
    return best


def zero_one_dp(items, cap):
    best = [0] * (cap + 1)
    for it in items:
        for c in range(cap, it.weight - 1, -1):
            best[c] = max(best[c], best[c - it.weight] + it.value)
    return best[cap]


class FractionalKnapsackTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(fractional_knapsack([], 10), (0, []))
        self.assertEqual(fractional_knapsack([Item("a", 4, 8)], 0)[0], 0)
        self.assertEqual(fractional_knapsack([Item("a", 4, 8)], 2)[0], 4)          # half of it
        self.assertEqual(fractional_knapsack([Item("a", 4, 8)], 9)[0], 8)          # all of it, room left
        # equal densities: stable order, the first listed is filled first
        total, take = fractional_knapsack([Item("a", 2, 4), Item("b", 3, 6)], 3)
        self.assertEqual((total, take), (6, [2, 1]))

    def test_clrs_figure(self):
        # CLRS Figure 15.3: 10 kg $60, 20 kg $100, 30 kg $120, knapsack 50 kg
        items = [Item("1", 10, 60), Item("2", 20, 100), Item("3", 30, 120)]
        total, take = fractional_knapsack(items, 50)
        self.assertEqual(total, 240)
        self.assertEqual(take, [10, 20, 20])
        self.assertEqual(zero_one_dp(items, 50), 220)   # greedy is not optimal for 0-1

    def test_optimal_vs_lp_enumeration(self):
        rng = random.Random(152)
        for _ in range(300):
            items = [Item(str(i), rng.randint(1, 9), rng.randint(1, 30)) for i in range(rng.randint(0, 8))]
            cap = rng.randint(0, 30)
            total, take = fractional_knapsack(items, cap)
            self.assertEqual(total, lp_brute_force(items, cap))
            self.assertLessEqual(sum(take), cap)
            self.assertTrue(all(0 <= take[i] <= items[i].weight for i in range(len(items))))
            self.assertLessEqual(sum(1 for i in range(len(items)) if 0 < take[i] < items[i].weight), 1)
            self.assertGreaterEqual(total, zero_one_dp(items, cap))

    def test_barge(self):
        items = load(Path(__file__).resolve().parents[1] / "data" / "barge_cargo.csv")
        total, take = fractional_knapsack(items, CAPACITY)
        self.assertEqual(total, 219)
        self.assertEqual([items[i].name for i in by_density(items)],
                         ["Cocoa beans", "Crude palm oil", "Diesel", "Rice", "Raw sugar", "Urea fertiliser"])
        self.assertEqual(dict((items[i].name, take[i]) for i in range(len(items)) if take[i]),
                         {"Cocoa beans": 5, "Crude palm oil": 20, "Diesel": 15, "Rice": 10})
        self.assertEqual(total, lp_brute_force(items, CAPACITY))


if __name__ == "__main__":
    unittest.main()
