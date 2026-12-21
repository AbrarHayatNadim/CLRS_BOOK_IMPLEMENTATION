import io
import math
import random
import unittest
from contextlib import redirect_stdout

from parallel_merge_sort import find_split_point, lcg_keys, main, p_merge, p_merge_sort


class ParallelMergeSortTests(unittest.TestCase):
    def test_edges(self):
        for a in ([], [1], [2, 1], [1, 1], [3, 2, 1], [5, 5, 5, 5, 5]):
            b = list(a)
            p_merge_sort(b)
            self.assertEqual(b, sorted(a))

    def test_random_against_sorted(self):
        rng = random.Random(11)
        for n in range(0, 80):
            a = [rng.randint(-20, 20) for _ in range(n)]
            b = list(a)
            p_merge_sort(b)
            self.assertEqual(b, sorted(a))

    def test_find_split_point(self):
        A = [1, 3, 3, 5, 9]
        for x in range(0, 11):
            q, _ = find_split_point(A, 0, 4, x)
            self.assertEqual(q, next((i for i, v in enumerate(A) if x <= v), 5))
        self.assertEqual(find_split_point(A, 2, 1, 4), (2, 0))      # empty range

    def test_p_merge_every_split(self):
        rng = random.Random(5)
        for _ in range(200):
            a, b = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 7))), \
                   sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 7)))
            A = a + b
            if len(A) < 2:
                continue
            p_merge(A, 0, len(a) - 1, len(A) - 1)
            self.assertEqual(A, sorted(a + b))

    def test_work_and_span_bounds(self):
        prev_span = 0
        for k in range(1, 12):
            n = 2 ** k
            keys = lcg_keys(n, seed=k)
            w, s = p_merge_sort(keys)
            lg = math.log2(n)
            self.assertEqual(keys, sorted(keys))
            self.assertLessEqual(w, 8 * n * lg + 8 * n)                 # Theta(n lg n) work
            self.assertGreaterEqual(w, n * lg)
            self.assertLessEqual(s, 4 * lg ** 3 + 10)                   # O(lg^3 n) span
            self.assertGreaterEqual(s, prev_span)
            self.assertLess(s, w)
            prev_span = s

    def test_lcg_documented_values(self):
        self.assertEqual(lcg_keys(3, seed=1, mod=1 << 31), [908834774, 1093944153, 1392341196])

    def test_real_world_output(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        t = out.getvalue()
        self.assertIn("Time order: 87 S2 auth, 143 S2 risk, 230 S2 3DS, 371 S1 3DS, 412 S1 auth, 506 S2 capture, "
                      "655 S1 capture, 918 S1 settle", t)
        self.assertIn("n = 8: work 138, span 40, parallelism 3.45", t)
        self.assertIn("n = 1024: work 53637, span 388", t)
        self.assertIn("n = 16384: work 1194890, span 849", t)


if __name__ == "__main__":
    unittest.main()
