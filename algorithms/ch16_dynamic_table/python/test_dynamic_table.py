import random
import unittest
from fractions import Fraction
from pathlib import Path

from dynamic_table import DynamicTable, load, run


class DynamicTableTests(unittest.TestCase):
    def check_invariants(self, t, ref):
        self.assertEqual(sorted(t.items()), sorted(ref))
        self.assertEqual(t.num, len(ref))
        self.assertTrue(all(v is None for v in t.table[t.num:]))
        if t.num:                                   # non-empty: 1/4 <= alpha <= 1
            self.assertLessEqual(t.num, t.size)
            self.assertGreaterEqual(4 * t.num, t.size)
        self.assertTrue(t.size == 0 or t.size & (t.size - 1) == 0)   # sizes are powers of 2
        self.assertGreaterEqual(t.potential(), 0)

    def test_edges(self):
        t = DynamicTable()
        self.assertEqual((t.size, t.num, t.potential()), (0, 0, 0))
        with self.assertRaises(KeyError):
            t.delete("x")
        t.insert("a")
        self.assertEqual((t.size, t.history[-1].actual), (1, 1))
        t.insert("b")                               # full: 1 -> 2, one copy
        self.assertEqual((t.size, t.history[-1].actual), (2, 2))
        with self.assertRaises(KeyError):
            t.delete("zzz")
        t.insert("a")                               # duplicates are allowed
        t.delete("a")
        self.assertEqual(sorted(t.items()), ["a", "b"])
        for x in ("a", "b"):
            t.delete(x)
        self.assertEqual(t.num, 0)

    def test_random_invariants(self):
        rng = random.Random(41)
        for _ in range(200):
            t, ref, label = DynamicTable(), [], 0
            for _ in range(rng.randint(0, 120)):
                if not ref or rng.random() < rng.choice([0.3, 0.5, 0.7]):
                    t.insert(label); ref.append(label); label += 1
                    self.assertLessEqual(t.history[-1].amortized, 3)
                else:
                    x = rng.choice(ref)
                    t.delete(x); ref.remove(x)
                    self.assertLessEqual(t.history[-1].amortized, 2)
                self.check_invariants(t, ref)
                ins = sum(r.op == "insert" for r in t.history)
                dels = len(t.history) - ins
                # Phi_0 = 0 and Phi >= 0, so total actual <= total amortized <= 3*inserts + 2*deletes
                self.assertEqual(t.total_actual(), t.total_amortized() - t.potential())
                self.assertLessEqual(t.total_actual(), 3 * ins + 2 * dels)

    def test_thrash_pattern(self):
        # Insert/delete alternating at a power of two: halving at 1/4 (not 1/2) prevents thrashing.
        t = DynamicTable()
        for i in range(16):
            t.insert(i)
        before = t.total_actual()
        for _ in range(50):
            t.insert("x"); t.delete("x")
        self.assertEqual(t.total_actual() - before, 100 + 16)   # one expansion (16 copies), then 100 unit-cost ops
        self.assertEqual(t.size, 32)

    def test_transfers(self):
        ops = load(Path(__file__).resolve().parents[1] / "data" / "transfers.csv")
        t = run(ops)
        self.assertEqual(len(ops), 17)
        self.assertEqual(t.total_actual(), 36)
        self.assertEqual([r.actual for r in t.history],
                         [1, 2, 3, 1, 5, 1, 1, 1, 9, 1, 1, 1, 1, 1, 4, 1, 2])
        self.assertEqual([r.size for r in t.history],
                         [1, 2, 4, 4, 8, 8, 8, 8, 16, 16, 16, 16, 16, 16, 8, 8, 4])
        self.assertEqual(t.items(), ["T6"])
        self.assertEqual(t.total_amortized(), Fraction(37))


if __name__ == "__main__":
    unittest.main()
