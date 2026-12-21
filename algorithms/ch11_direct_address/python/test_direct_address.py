import random
import unittest
from pathlib import Path

from direct_address import Booking, DirectAddressTable, load, run


class DirectAddressTests(unittest.TestCase):
    def test_empty_and_single(self):
        t = DirectAddressTable(0, 0)
        self.assertIsNone(t.search(0))
        t.insert(Booking(0, "A"))
        self.assertEqual(t.search(0).ref, "A")
        t.delete(0)
        self.assertIsNone(t.search(0))
        self.assertEqual(t.items(), [])

    def test_out_of_universe(self):
        t = DirectAddressTable(1, 12)
        for k in (0, 13, -5):
            with self.assertRaises(KeyError):
                t.search(k)
            with self.assertRaises(KeyError):
                t.insert(Booking(k, "X"))
        with self.assertRaises(ValueError):
            DirectAddressTable(5, 4)

    def test_delete_missing_is_noop(self):
        t = DirectAddressTable(1, 5)
        t.delete(3)
        self.assertEqual(t.items(), [])

    def test_insert_overwrites_same_key(self):
        t = DirectAddressTable(1, 5)
        t.insert(Booking(2, "old")); t.insert(Booking(2, "new"))
        self.assertEqual(t.search(2).ref, "new")
        self.assertEqual(len(t.items()), 1)

    def test_random_against_dict(self):
        rng = random.Random(23)
        for trial in range(40):
            lo, hi = rng.randint(-5, 5), 0
            hi = lo + rng.randint(0, 30)
            t, ref = DirectAddressTable(lo, hi), {}
            for _ in range(200):
                k, r = rng.randint(lo, hi), rng.random()
                if r < 0.45:
                    v = f"v{rng.randint(0, 999)}"
                    t.insert(Booking(k, v)); ref[k] = v
                elif r < 0.7:
                    t.delete(k); ref.pop(k, None)
                else:
                    got = t.search(k)
                    self.assertEqual(None if got is None else got.ref, ref.get(k))
            self.assertEqual({b.seat: b.ref for b in t.items()}, ref)
            self.assertEqual([b.seat for b in t.items()], sorted(ref))   # slots are in key order

    def test_constant_accesses(self):
        t = DirectAddressTable(0, 999)
        for k in range(0, 1000, 7):
            t.insert(Booking(k, "x"))
        before = t.stats.accesses
        t.search(994); t.search(3)
        self.assertEqual(t.stats.accesses - before, 2)   # one slot per operation, whatever n is

    def test_bookings(self):
        ops = load(Path(__file__).resolve().parents[1] / "data" / "bookings.csv")
        t = DirectAddressTable(1, 12)
        s = run(ops, t)
        self.assertEqual([(b.seat, b.ref) for b in t.items()],
                         [(1, "BK104"), (3, "BK106"), (7, "BK101"), (8, "BK107"), (12, "BK103")])
        self.assertEqual((s.booked, s.rejected, s.cancelled, s.cancel_empty, s.hits, s.misses), (6, 1, 1, 1, 1, 1))
        self.assertEqual(t.stats.accesses, 18)


if __name__ == "__main__":
    unittest.main()
