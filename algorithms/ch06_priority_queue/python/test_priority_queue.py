import heapq
import random
import unittest
from pathlib import Path

from priority_queue import MaxPriorityQueue, load, run


class PriorityQueueTests(unittest.TestCase):
    def test_empty(self):
        pq = MaxPriorityQueue()
        with self.assertRaises(IndexError):
            pq.extract_max()
        with self.assertRaises(IndexError):
            pq.maximum()

    def test_one_item(self):
        pq = MaxPriorityQueue()
        pq.insert("a", 5)
        self.assertEqual(pq.maximum(), (5, "a"))
        self.assertEqual(pq.extract_max(), (5, "a"))
        self.assertEqual(len(pq), 0)

    def test_increase_key_rejects_decrease(self):
        pq = MaxPriorityQueue()
        pq.insert("a", 5)
        with self.assertRaises(ValueError):
            pq.increase_key("a", 3)

    def test_random_against_heapq(self):
        rng = random.Random(10)
        for trial in range(40):
            pq, ref, keys, nxt = MaxPriorityQueue(), [], {}, 0
            for _ in range(120):
                r = rng.random()
                if r < 0.5 or not keys:
                    name, k = f"x{nxt}", rng.randint(0, 50); nxt += 1
                    pq.insert(name, k); keys[name] = k
                elif r < 0.75:
                    name = rng.choice(sorted(keys)); k = keys[name] + rng.randint(0, 20)
                    pq.increase_key(name, k); keys[name] = k
                else:
                    k, name = pq.extract_max()
                    self.assertEqual(k, max(keys.values()))
                    self.assertEqual(keys.pop(name), k)
                self.assertTrue(pq.is_heap())
            ref = [-k for k in keys.values()]
            heapq.heapify(ref)
            while ref:
                self.assertEqual(pq.extract_max()[0], -heapq.heappop(ref))

    def test_er_triage(self):
        served, pq = run(load(Path(__file__).resolve().parents[1] / "data" / "er_triage.csv"))
        self.assertEqual([(p, k) for k, p in served], [("P5", 90), ("P3", 85), ("P2", 75), ("P4", 60)])
        self.assertEqual(sorted((p for k, p in pq.A)), ["P1", "P6", "P7"])
        self.assertEqual(pq.maximum(), (55, "P6"))
        self.assertEqual((pq.stats.comparisons, pq.stats.swaps), (18, 9))


if __name__ == "__main__":
    unittest.main()
