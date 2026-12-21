import random
import unittest
from pathlib import Path

from stack import Stack, StackOverflow, StackUnderflow, check_brackets, load


def reference_balanced(s):
    """Brute force: repeatedly delete adjacent matching pairs."""
    t = "".join(c for c in s if c in "()[]{}")
    while True:
        u = t.replace("()", "").replace("[]", "").replace("{}", "")
        if u == t:
            return t == ""
        t = u


class StackTests(unittest.TestCase):
    def test_empty_and_underflow(self):
        s = Stack(3)
        self.assertTrue(s.stack_empty())
        with self.assertRaises(StackUnderflow):
            s.pop()
        with self.assertRaises(StackUnderflow):
            s.peek()

    def test_lifo_and_overflow(self):
        s = Stack(3)
        for x in "abc":
            s.push(x)
        self.assertEqual(s.items(), ["a", "b", "c"])
        with self.assertRaises(StackOverflow):
            s.push("d")
        self.assertEqual(len(s), 3)                      # failed push changed nothing
        self.assertEqual([s.pop(), s.pop(), s.pop()], ["c", "b", "a"])
        self.assertTrue(s.stack_empty())
        with self.assertRaises(ValueError):
            Stack(0)

    def test_random_ops_against_list(self):
        rng = random.Random(4)
        s, ref = Stack(10), []
        for _ in range(3000):
            if rng.random() < 0.55:
                x = rng.randint(0, 99)
                if len(ref) == 10:
                    with self.assertRaises(StackOverflow):
                        s.push(x)
                else:
                    s.push(x); ref.append(x)
            else:
                if not ref:
                    with self.assertRaises(StackUnderflow):
                        s.pop()
                else:
                    self.assertEqual(s.pop(), ref.pop())
            self.assertEqual(s.items(), ref)             # invariant: top = len, S[0..top-1] = contents
            self.assertEqual(s.stack_empty(), not ref)

    def test_brackets_edges(self):
        self.assertTrue(check_brackets("").ok)
        self.assertTrue(check_brackets("=A1+B1").ok)
        self.assertFalse(check_brackets(")").ok)
        self.assertFalse(check_brackets("(").ok)
        self.assertFalse(check_brackets("([)]").ok)
        v = check_brackets("((((x))))", capacity=3)
        self.assertFalse(v.ok)
        self.assertIn("deeper than 3", v.message)
        self.assertTrue(check_brackets("((((x))))", capacity=4).ok)

    def test_brackets_random_vs_reference(self):
        rng = random.Random(11)
        for _ in range(4000):
            s = "".join(rng.choice("()[]{}x") for _ in range(rng.randint(0, 12)))
            self.assertEqual(check_brackets(s, capacity=20).ok, reference_balanced(s), s)

    def test_formulas(self):
        f = load(Path(__file__).resolve().parents[1] / "data" / "formulas.txt")
        v = [check_brackets(x) for x in f]
        self.assertEqual([x.ok for x in v], [True, True, True, False, False, False])
        self.assertEqual([x.position for x in v[3:]], [16, 21, 9])
        self.assertEqual(v[3].message, "'}' at column 16 closes '(' from column 10")


if __name__ == "__main__":
    unittest.main()
