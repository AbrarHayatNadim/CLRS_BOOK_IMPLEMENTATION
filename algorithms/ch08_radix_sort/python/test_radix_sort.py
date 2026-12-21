import random
import unittest
from pathlib import Path

from radix_sort import DIGITS, counting_sort_by_digit, digit, load, radix_sort


class RadixSortTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(radix_sort([], 3), [])
        self.assertEqual(radix_sort([7], 3), [7])
        self.assertEqual(radix_sort([5, 5, 5], 1), [5, 5, 5])
        self.assertEqual(radix_sort([100, 1, 10, 0], 3), [0, 1, 10, 100])

    def test_rejects_too_many_digits(self):
        with self.assertRaises(ValueError):
            radix_sort([1000], 3)

    def test_digit(self):
        self.assertEqual([digit(507, i) for i in range(3)], [7, 0, 5])

    def test_random(self):
        rng = random.Random(15)
        for n in range(80):
            d = rng.randint(1, 5)
            a = [rng.randrange(10 ** d) for _ in range(n)]
            self.assertEqual(radix_sort(a, d), sorted(a))

    def test_other_base(self):
        rng = random.Random(16)
        a = [rng.randrange(2 ** 16) for _ in range(200)]
        self.assertEqual(radix_sort(a, 2, base=256), sorted(a))    # two 8-bit passes

    def test_digit_pass_is_stable(self):
        a = [(3, "a"), (13, "b"), (23, "c"), (3, "d")]
        self.assertEqual(counting_sort_by_digit(a, 0, key=lambda x: x[0]), a)   # all ones digits equal

    def test_cheques(self):
        cheques = load(Path(__file__).resolve().parents[1] / "data" / "cheques.csv")
        passes = []
        out = radix_sort(cheques, DIGITS, key=lambda c: c.branch, on_step=lambda i, a: passes.append(a))
        self.assertEqual([c.branch for c in passes[0]], [861, 132, 132, 503, 864, 507, 238, 129])
        self.assertEqual([c.cheque_id for c in out], ["CQ4", "CQ2", "CQ8", "CQ7", "CQ5", "CQ1", "CQ6", "CQ3"])


if __name__ == "__main__":
    unittest.main()
