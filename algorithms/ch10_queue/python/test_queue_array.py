import random
import unittest
from collections import deque
from pathlib import Path

from queue_array import Queue, QueueOverflow, QueueUnderflow, load, run_desk


class QueueTests(unittest.TestCase):
    def test_empty_underflow(self):
        q = Queue(3)
        self.assertTrue(q.queue_empty())
        with self.assertRaises(QueueUnderflow):
            q.dequeue()
        with self.assertRaises(ValueError):
            Queue(1)

    def test_capacity_is_n_minus_1_and_overflow(self):
        q = Queue(4)
        for x in "abc":
            q.enqueue(x)
        self.assertTrue(q.queue_full())
        with self.assertRaises(QueueOverflow):
            q.enqueue("d")
        self.assertEqual(q.items(), ["a", "b", "c"])       # failed enqueue changed nothing
        self.assertEqual([q.dequeue() for _ in range(3)], ["a", "b", "c"])
        self.assertTrue(q.queue_empty())

    def test_wrap_around(self):
        q = Queue(3)
        for k in range(10):                                  # head and tail wrap many times
            q.enqueue(k); q.enqueue(k + 100)
            self.assertEqual(q.dequeue(), k)
            self.assertEqual(q.dequeue(), k + 100)
            self.assertTrue(0 <= q.head < 3 and 0 <= q.tail < 3)

    def test_random_ops_against_deque(self):
        rng = random.Random(6)
        for n in (2, 3, 5, 8):
            q, ref = Queue(n), deque()
            for _ in range(3000):
                if rng.random() < 0.5:
                    x = rng.randint(0, 99)
                    if len(ref) == n - 1:
                        with self.assertRaises(QueueOverflow):
                            q.enqueue(x)
                    else:
                        q.enqueue(x); ref.append(x)
                elif not ref:
                    with self.assertRaises(QueueUnderflow):
                        q.dequeue()
                else:
                    self.assertEqual(q.dequeue(), ref.popleft())
                # invariants: size from head/tail, contents in FIFO order, empty/full tests
                self.assertEqual(q.items(), list(ref))
                self.assertEqual(q.queue_empty(), len(ref) == 0)
                self.assertEqual(q.queue_full(), len(ref) == n - 1)

    def test_desk_log(self):
        log = load(Path(__file__).resolve().parents[1] / "data" / "desk_log.csv")
        rep, q = run_desk(log, 6)
        self.assertEqual(rep.served, ["T101", "T102", "T103", "T104", "T105", "T106", "T108"])
        self.assertEqual(rep.rejected, ["T107"])
        self.assertEqual(rep.idle_serves, 1)
        self.assertEqual(sum(rep.waits), 66)
        self.assertEqual(f"{rep.avg_wait:.1f}", "9.4")
        self.assertEqual((q.head, q.tail), (1, 1))


if __name__ == "__main__":
    unittest.main()
