import random
import unittest
from pathlib import Path

from linear_probing import LinearProbingTable, Stats, TableOverflow, load, run


def invariant(t):
    """Every key k at slot q has no empty slot on its probe path h1(k), h1(k)+1, ..., q."""
    for q, s in enumerate(t.T):
        if s is None:
            continue
        p = t.h1(s[0])
        while p != q:
            if t.T[p] is None:
                return False
            p = (p + 1) % t.m
    return True


class LinearProbingTests(unittest.TestCase):
    def test_g(self):
        t = LinearProbingTable(11)
        self.assertEqual(t.g(880412, 7), 2)        # home 5, sitting in slot 7: third probe
        self.assertEqual(t.g(880571, 0), 1)        # home 10, wrapped to slot 0
        self.assertEqual(t.g(880571, 10), 0)

    def test_empty_single_missing(self):
        t = LinearProbingTable(1)
        self.assertIsNone(t.search(5))
        self.assertFalse(t.delete(5))               # deleting a missing key
        t.insert(5, "a")
        self.assertEqual(t.get(5), "a")
        with self.assertRaises(TableOverflow):
            t.insert(6, "b")
        self.assertTrue(t.delete(5))
        self.assertEqual((t.n, t.items()), (0, []))
        with self.assertRaises(ValueError):
            LinearProbingTable(0)

    def test_full_table_and_delete(self):
        t = LinearProbingTable(7)
        keys = [3, 10, 17, 4, 0, 7, 6]             # heavy collisions plus wrap-around
        for k in keys:
            t.insert(k, k)
        self.assertEqual(t.load_factor(), 1.0)
        with self.assertRaises(TableOverflow):
            t.insert(99, 0)
        self.assertIsNone(t.search(99))            # full table: unsuccessful search stops after m probes
        t.delete(10)                                # delete inside a full table: the scan ends at the new hole
        self.assertTrue(invariant(t))
        self.assertEqual(sorted(k for k, _ in t.items()), sorted(set(keys) - {10}))
        for k in set(keys) - {10}:
            self.assertEqual(t.get(k), k)

    def test_random_against_dict(self):
        rng = random.Random(27)
        for m in (1, 2, 5, 11, 31):
            t, ref = LinearProbingTable(m), {}
            for _ in range(1500):
                k, r = rng.randint(0, 3 * m), rng.random()
                if r < 0.45 and (k in ref or len(ref) < m):
                    v = rng.randint(0, 99); t.put(k, v); ref[k] = v
                elif r < 0.75:
                    self.assertEqual(t.delete(k), ref.pop(k, None) is not None)
                else:
                    self.assertEqual(t.get(k), ref.get(k))
                self.assertEqual(t.n, len(ref))
                self.assertTrue(invariant(t))
            self.assertEqual(dict(t.items()), ref)

    def test_no_tombstones_after_churn(self):
        # after thousands of insert/delete cycles every occupied slot holds a live key (no DELETED markers)
        rng = random.Random(11)
        t, live = LinearProbingTable(101), set()
        for _ in range(5000):
            k = rng.randint(0, 10 ** 6)
            if len(live) < 50 and k not in live:
                t.insert(k, 0); live.add(k)
            elif live:
                x = rng.choice(sorted(live)); t.delete(x); live.discard(x)
        self.assertEqual({k for k, _ in t.items()}, live)
        self.assertEqual(sum(s is not None for s in t.T), len(live))
        self.assertTrue(invariant(t))
        self.assertTrue(all(t.search(k) is not None for k in live))

    def test_payments(self):
        ops = load(Path(__file__).resolve().parents[1] / "data" / "payments.csv")
        st = Stats(); t = LinearProbingTable(11, stats=st)
        res = run(ops, t)
        self.assertEqual(" ".join(res), "+880102@3(1) +880190@4(2) +880257@5(2) +880336@6(1) +880412@7(3) +880494@10(1) "
                                        "+880571@0(2) +880649@1(2) -880190:ok(2) -880571:ok(2) ?880412:5(1) "
                                        "?880190:miss(5) ?880649:0(1) -880723:missing(1)")
        self.assertEqual([None if s is None else s[0] for s in t.T],
                         [880649, None, None, 880102, 880257, 880412, 880336, None, None, None, 880494])
        self.assertEqual((t.n, st.probes, st.moves), (6, 26, 3))


if __name__ == "__main__":
    unittest.main()
