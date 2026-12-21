import random
import unittest
from pathlib import Path

from chaining import ChainedHashTable, Stats, load, run, string_key


class ChainingTests(unittest.TestCase):
    def test_string_key_known_values(self):
        # fixed values shared with the Java tests: both languages must agree bit for bit
        self.assertEqual(string_key(""), 0)
        self.assertEqual(string_key("a"), 97)
        self.assertEqual(string_key("ab"), 97 * 128 + 98)
        self.assertEqual(string_key("priya@mail.my"), 2093518601)
        self.assertEqual(string_key("tan@mail.my"), 2056231385)
        self.assertTrue(all(0 <= string_key(f"user{i}@x.com") < 2 ** 31 - 1 for i in range(500)))

    def test_empty_and_single(self):
        t = ChainedHashTable(1)
        self.assertIsNone(t.get("a"))
        self.assertFalse(t.delete("a"))                # deleting a missing key
        t.put("a", 1)
        self.assertEqual(t.get("a"), 1)
        self.assertTrue(t.delete("a"))
        self.assertEqual((t.n, t.items()), (0, []))
        with self.assertRaises(ValueError):
            ChainedHashTable(0)

    def test_head_insertion_and_unlink(self):
        t = ChainedHashTable(1)                        # every key collides: one chain
        for k in "abcd":
            t.insert(k, k.upper())
        self.assertEqual([x.key for x in t.chain(0)], ["d", "c", "b", "a"])
        for k in ("c", "d", "a"):                      # middle, head, tail
            t.delete(k)
        self.assertEqual([x.key for x in t.chain(0)], ["b"])
        self.assertIsNone(t.T[0].prev)
        self.assertIsNone(t.T[0].next)

    def test_random_against_dict(self):
        rng = random.Random(24)
        for m in (1, 2, 5, 7, 13):
            t, ref = ChainedHashTable(m), {}
            for _ in range(600):
                k, r = f"c{rng.randint(0, 40)}@bank.my", rng.random()
                if r < 0.45:
                    v = rng.randint(0, 999); t.put(k, v); ref[k] = v
                elif r < 0.7:
                    self.assertEqual(t.delete(k), ref.pop(k, None) is not None)
                else:
                    self.assertEqual(t.get(k), ref.get(k))
                self.assertEqual(t.n, len(ref))
            self.assertEqual(dict(t.items()), ref)
            for j in range(m):                         # every key sits in the chain its hash names
                self.assertTrue(all(t.h(x.key) == j for x in t.chain(j)))

    def test_load_factor_and_chain_walks(self):
        rng = random.Random(7)
        keys = [f"acct{rng.randint(0, 10 ** 9)}" for _ in range(400)]
        keys = list(dict.fromkeys(keys))
        for m in (50, 100, 400):
            st = Stats(); t = ChainedHashTable(m, stats=st)
            for k in keys:
                t.insert(k, 1)
            self.assertAlmostEqual(t.load_factor(), len(keys) / m)
            self.assertEqual(sum(len(t.chain(j)) for j in range(m)), len(keys))
            st.comparisons = 0
            for i in range(len(keys)):
                t.search(f"missing{i}")
            avg = st.comparisons / len(keys)           # unsuccessful search walks a whole chain: about alpha
            self.assertLess(avg, 2.0 * t.load_factor() + 1)

    def test_customers(self):
        ops = load(Path(__file__).resolve().parents[1] / "data" / "customers.csv")
        st = Stats(); t = ChainedHashTable(7, stats=st)
        s = run(ops, t)
        self.assertEqual([len(t.chain(j)) for j in range(7)], [1, 0, 2, 1, 1, 2, 2])
        self.assertEqual([x.key for x in t.chain(6)], ["hafiz@mail.my", "farid@mail.my"])
        self.assertEqual((t.n, s.added, s.hits, s.misses, s.deleted, s.delete_missing), (9, 10, 1, 1, 1, 1))
        self.assertEqual(st.comparisons, 10)
        self.assertEqual(f"{t.load_factor():.2f}", "1.29")


if __name__ == "__main__":
    unittest.main()
