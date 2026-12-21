import random
import unittest
from pathlib import Path

from open_addressing import DELETED, OpenAddressTable, Stats, TableOverflow, load, run, string_key


def reachable(t):
    """Invariant: every stored key is found by following its probe sequence without meeting NIL."""
    for q, s in enumerate(t.T):
        if s is None or s is DELETED:
            continue
        for i in range(t.m):
            p = t.probe(s[0], i)
            if p == q:
                break
            if t.T[p] is None:
                return False
    return True


class OpenAddressingTests(unittest.TestCase):
    def test_known_keys_shared_with_java(self):
        self.assertEqual(string_key("net"), 1815284)
        self.assertEqual(string_key("gross"), 2119956991)
        t = OpenAddressTable(13, 11)
        self.assertEqual((t.h1("net"), t.h2("net")), (3, 10))
        self.assertEqual([t.probe("net", i) for i in range(4)], [3, 0, 10, 7])

    def test_probe_sequence_is_permutation(self):
        t = OpenAddressTable(13, 11)
        for name in ("rate", "x", "payroll_total", "a" * 20):
            self.assertEqual(sorted(t.probe(name, i) for i in range(13)), list(range(13)))

    def test_empty_single_and_missing(self):
        t = OpenAddressTable(13, 11)
        self.assertIsNone(t.search("x"))
        self.assertFalse(t.delete("x"))          # deleting a missing key
        t.insert("x", 1)
        self.assertEqual(t.get("x"), 1)
        self.assertTrue(t.delete("x"))
        self.assertIsNone(t.get("x"))
        self.assertIs(t.T[t.probe("x", 0)], DELETED)
        self.assertEqual(t.n, 0)

    def test_full_table(self):
        t = OpenAddressTable(7, 5)
        names = [f"v{i}" for i in range(7)]
        for k in names:
            t.insert(k, k)
        self.assertEqual(t.load_factor(), 1.0)
        with self.assertRaises(TableOverflow):
            t.insert("extra", 0)
        self.assertIsNone(t.search("extra"))        # unsuccessful search on a full table stops after m probes
        self.assertTrue(all(t.get(k) == k for k in names))
        t.delete("v3")
        t.insert("extra", 0)                         # the tombstone is reused
        self.assertEqual(t.get("extra"), 0)

    def test_tombstone_keeps_search_working(self):
        t = OpenAddressTable(13, 11)
        for k in ("rate", "hours", "gross", "epf", "socso", "eis", "tax", "net", "bonus"):
            t.insert(k, 0)
        t.delete("hours")                            # slot 0 lies on net's probe path 3 -> 0 -> 10 -> 7
        self.assertEqual(t.search("net"), 7)
        t.T[0] = None                                # what naive deletion would do ...
        self.assertIsNone(t.search("net"))           # ... net would be lost

    def test_random_against_dict(self):
        rng = random.Random(26)
        for m, m2 in ((13, 11), (31, 29), (7, 5)):
            t, ref = OpenAddressTable(m, m2), {}
            for _ in range(800):
                k, r = f"id{rng.randint(0, 2 * m)}", rng.random()
                if r < 0.45 and (k in ref or len(ref) < m):
                    try:
                        v = rng.randint(0, 99); t.put(k, v); ref[k] = v
                    except TableOverflow:          # every slot holds a key or a tombstone? only if truly full
                        self.assertEqual(len(ref), m)
                elif r < 0.7:
                    self.assertEqual(t.delete(k), ref.pop(k, None) is not None)
                else:
                    self.assertEqual(t.get(k), ref.get(k))
                self.assertEqual(t.n, len(ref))
                self.assertTrue(reachable(t))
            self.assertEqual(dict(t.items()), ref)

    def test_load_factor_vs_probes(self):
        # unsuccessful search costs at most 1/(1 - alpha) probes in expectation (uniform hashing)
        rng = random.Random(9)
        for alpha in (0.25, 0.5, 0.75):
            st = Stats(); t = OpenAddressTable(1009, 1007, stats=st)
            for i in range(int(alpha * 1009)):
                t.insert(f"k{rng.randint(0, 10 ** 9)}_{i}", i)
            st.probes = 0
            for i in range(2000):
                t.search(f"absent{i}")
            self.assertLess(st.probes / 2000, 1.5 / (1 - alpha))

    def test_symbols(self):
        ops = load(Path(__file__).resolve().parents[1] / "data" / "symbols.csv")
        st = Stats(); t = OpenAddressTable(13, 11, stats=st)
        res = run(ops, t)
        self.assertEqual(" ".join(res), "rate@8(1) hours@0(1) gross@9(1) epf@2(2) socso@10(1) eis@3(3) tax@5(2) "
                                        "net@7(4) bonus@6(2) net?7(4) pcb?miss(3) hours-ok(1) net?7(4) allow@0(1)")
        self.assertEqual((t.n, st.probes), (9, 30))


if __name__ == "__main__":
    unittest.main()
