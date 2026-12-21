import random
import unittest
from collections import OrderedDict
from pathlib import Path

from linked_list import DoublyLinkedList, LRUCache, Node, load, replay


def check_invariants(tc, L):
    """Sentinel links form one cycle; prev and next agree; size matches."""
    x, n = L.nil, 0
    while True:
        tc.assertIs(x.next.prev, x)
        tc.assertIs(x.prev.next, x)
        x = x.next
        if x is L.nil:
            break
        n += 1
        tc.assertLessEqual(n, 10 ** 6)
    tc.assertEqual(n, L.size)
    tc.assertEqual(L.keys(), list(reversed(L.keys_backward())))


class LinkedListTests(unittest.TestCase):
    def test_empty(self):
        L = DoublyLinkedList()
        self.assertIsNone(L.list_search(1))
        self.assertIsNone(L.first()); self.assertIsNone(L.last())
        self.assertIs(L.nil.next, L.nil); self.assertIs(L.nil.prev, L.nil)
        with self.assertRaises(ValueError):
            L.list_delete(L.nil)
        check_invariants(self, L)

    def test_prepend_insert_delete(self):
        L = DoublyLinkedList()
        a, b, c = Node("a"), Node("b"), Node("c")
        L.list_prepend(a)                 # a
        L.list_prepend(c)                 # c a
        L.list_insert(b, c)               # c b a
        self.assertEqual(L.keys(), ["c", "b", "a"])
        L.list_delete(b)
        self.assertEqual(L.keys(), ["c", "a"])
        L.list_delete(a); L.list_delete(c)   # delete the last element, then the only one
        self.assertEqual(L.keys(), [])
        check_invariants(self, L)

    def test_random_ops_against_python_list(self):
        rng = random.Random(21)
        L, ref, nodes = DoublyLinkedList(), [], {}
        for step in range(3000):
            op = rng.random()
            if op < 0.35 or not ref:
                k = step
                nodes[k] = Node(k); L.list_prepend(nodes[k]); ref.insert(0, k)
            elif op < 0.6:
                y = rng.choice(ref); k = step
                nodes[k] = Node(k); L.list_insert(nodes[k], nodes[y]); ref.insert(ref.index(y) + 1, k)
            elif op < 0.85:
                k = rng.choice(ref); L.list_delete(nodes[k]); ref.remove(k)
            else:
                k = rng.choice(ref + [-1])
                x = L.list_search(k)
                self.assertEqual(x.key if x else -1, k if k in ref else -1)
            if step % 50 == 0:
                check_invariants(self, L)
            self.assertEqual(L.size, len(ref))
        self.assertEqual(L.keys(), ref)

    def test_lru_against_ordereddict(self):
        rng = random.Random(2)
        for cap in (1, 2, 4):
            c, ref = LRUCache(cap), OrderedDict()
            for _ in range(500):
                k = rng.randint(0, 6)
                c.get(k, lambda key: key * 10)
                if k in ref:
                    ref.move_to_end(k)
                else:
                    if len(ref) == cap:
                        ref.popitem(last=False)
                    ref[k] = k * 10
                self.assertEqual(c.L.keys(), list(reversed(ref)))
            check_invariants(self, c.L)
        with self.assertRaises(ValueError):
            LRUCache(0)

    def test_quotes(self):
        rows = load(Path(__file__).resolve().parents[1] / "data" / "quote_requests.csv")
        c = replay(rows)
        self.assertEqual((c.report.hits, c.report.misses), (4, 6))
        self.assertEqual(c.report.evicted, ["SGD/MYR", "USD/MYR"])
        self.assertEqual(c.L.keys(), ["EUR/MYR", "BDT/MYR", "SGD/MYR", "GBP/MYR"])
        self.assertEqual(c.L.probes, 27)
        self.assertEqual(c.L.list_search("SGD/MYR").value, 3.4530)   # refreshed after eviction


if __name__ == "__main__":
    unittest.main()
