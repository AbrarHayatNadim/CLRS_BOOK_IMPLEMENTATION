import random
import unittest
from pathlib import Path

from multipop_stack import AMORTIZED, MultipopStack, load, run


class MultipopStackTests(unittest.TestCase):
    def test_edges(self):
        st = MultipopStack()
        self.assertEqual(st.multipop(3), [])            # empty stack: MULTIPOP costs 0
        self.assertEqual(st.history[-1].actual, 0)
        with self.assertRaises(IndexError):
            st.pop()                                     # underflow
        st.push("a"); st.push("b")
        self.assertEqual(st.multipop(0), [])
        self.assertEqual(st.multipop(10), ["b", "a"])   # k > s pops only s items
        self.assertEqual(st.history[-1].actual, 2)
        self.assertTrue(st.stack_empty())

    def test_random_invariants(self):
        rng = random.Random(16)
        for trial in range(200):
            st, ref, label = MultipopStack(), [], 0
            for _ in range(rng.randint(0, 60)):
                r = rng.random()
                if r < 0.55:
                    st.push(label); ref.append(label); label += 1
                elif r < 0.75 and ref:
                    self.assertEqual(st.pop(), ref.pop())
                else:
                    k = rng.randint(0, 8)
                    expect = [ref.pop() for _ in range(min(k, len(ref)))]
                    self.assertEqual(st.multipop(k), expect)
                self.assertEqual(st.S, ref)
                rec = st.history[-1]
                self.assertEqual(rec.amortized, AMORTIZED[rec.op])
                self.assertEqual(rec.size, len(ref))                 # potential = items = credits
                n = len(st.history)
                pushes = sum(h.op == "push" for h in st.history)
                # aggregate: pops never exceed pushes, so total <= 2 * pushes <= 2n
                self.assertLessEqual(st.total_actual(), 2 * pushes)
                self.assertLessEqual(st.total_actual(), 2 * n)
                # potential method: sum actual = sum amortized - Phi(D_n) + Phi(D_0)
                self.assertEqual(st.total_actual(), st.total_amortized() - len(ref))
                self.assertLessEqual(st.total_actual(), st.total_amortized())

    def test_session(self):
        ops, ticker = load(Path(__file__).resolve().parents[1] / "data" / "session_orders.csv")
        st = run(ops)
        self.assertEqual(len(st.history), 12)
        self.assertEqual((st.total_actual(), st.total_amortized()), (17, 18))
        self.assertEqual([h.actual for h in st.history], [1, 1, 1, 1, 3, 1, 1, 1, 1, 1, 4, 1])
        self.assertEqual(st.history[4].popped, ["O4", "O3", "O2"])
        self.assertEqual(st.S, ["O9"])
        self.assertEqual(ticker["O9"], "SIME")


if __name__ == "__main__":
    unittest.main()
