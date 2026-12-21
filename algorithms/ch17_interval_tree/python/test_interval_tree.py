import random
import unittest
from pathlib import Path

from interval_tree import Interval, IntervalTree, load, run


class IntervalTreeTests(unittest.TestCase):
    def test_empty_and_single(self):
        t = IntervalTree()
        self.assertEqual(t.check(), 0)
        self.assertIsNone(t.interval_search(Interval(1, 2)))
        n = t.insert(Interval(5, 9))
        self.assertIs(t.interval_search(Interval(9, 12)), n)        # closed intervals: touching counts
        self.assertIsNone(t.interval_search(Interval(10, 12)))
        t.delete(n)
        self.assertIs(t.root, t.nil)
        t.check()

    def test_duplicate_lows(self):
        t = IntervalTree()
        for iv in (Interval(3, 4, "a"), Interval(3, 9, "b"), Interval(3, 5, "c")):
            t.insert(iv)
            t.check()
        self.assertEqual(t.interval_search(Interval(8, 8)).int.name, "b")

    def test_random_against_brute_force(self):
        rng = random.Random(43)
        for trial in range(30):
            t, ref = IntervalTree(), []
            for _ in range(rng.randint(0, 200)):
                if ref and rng.random() < 0.4:
                    iv = rng.choice(ref)
                    t.delete(t.find(iv))
                    ref.remove(iv)
                else:
                    lo = rng.randint(0, 500)
                    iv = Interval(lo, lo + rng.randint(0, 60), str(len(ref)) + "-" + str(trial) + "-" + str(_))
                    t.insert(iv)
                    ref.append(iv)
                t.check()                                            # RB properties + max after every op
                self.assertEqual(t.root.max if ref else float("-inf"), max((i.high for i in ref), default=float("-inf")))
            for _ in range(50):
                lo = rng.randint(-10, 560)
                q = Interval(lo, lo + rng.randint(0, 40))
                brute = [i for i in ref if i.overlaps(q)]
                hit = t.interval_search(q)
                if brute:
                    self.assertIsNotNone(hit)
                    self.assertTrue(hit.int.overlaps(q))
                else:
                    self.assertIsNone(hit)
                self.assertEqual(sorted(t.interval_search_all(q), key=id), sorted(brute, key=id))

    def test_meeting_rooms(self):
        bookings = load(Path(__file__).resolve().parents[1] / "data" / "bookings.csv")
        t, out = run(bookings)
        self.assertEqual(out, [
            "Bookings: 8  Height: 3  Root max: 17:00",
            "IT maintenance 12:50-13:10: clashes with Lunch & learn 12:30-13:15 (visited 3 nodes)",
            "Ad-hoc call 13:20-13:50: free (visited 4 nodes)",
            "Fire drill 10:20-10:40 affects: Credit committee 09:00-10:30, Client pitch 10:15-11:00",
            "After cancelling Lunch & learn: IT maintenance 12:50-13:10 free (visited 3 nodes)"])
        t.check()


if __name__ == "__main__":
    unittest.main()
