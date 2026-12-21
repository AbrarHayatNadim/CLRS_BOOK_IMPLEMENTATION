import io
import unittest
from contextlib import redirect_stdout

from parallel_fibonacci import (bounds, build, fib, greedy_schedule, main, span, span_formula, span_path, work,
                                work_formula)


class ParallelFibonacciTests(unittest.TestCase):
    def test_values_match_serial_fib(self):
        for n in range(0, 16):
            self.assertEqual(build(n)[0], fib(n))

    def test_base_cases(self):
        for n in (0, 1):
            v, dag = build(n)
            self.assertEqual((v, work(dag), span(dag), len(dag.edges)), (n, 1, 1, 0))

    def test_work_and_span_formulas(self):
        for n in range(0, 18):
            _, dag = build(n)
            self.assertEqual(work(dag), work_formula(n), f"work n={n}")
            self.assertEqual(span(dag), span_formula(n), f"span n={n}")

    def test_dag_shape(self):
        _, dag = build(6)
        inner = sum(1 for s in dag.strands if s.kind == "spawn")
        self.assertEqual(len(dag.edges), 5 * inner)                 # spawn, cont, call, 2 returns per instance
        self.assertTrue(all(u < v for u, v, _ in dag.edges))       # ids are a topological order
        path = span_path(dag)
        edges = {(u, v) for u, v, _ in dag.edges}
        self.assertTrue(all((a, b) in edges for a, b in zip(path, path[1:])))

    def test_greedy_schedule_is_valid_and_bounded(self):
        for n in range(0, 14):
            _, dag = build(n)
            t1, tinf = work(dag), span(dag)
            preds = {}
            for u, v, _ in dag.edges:
                preds.setdefault(v, []).append(u)
            for P in (1, 2, 3, 4, 7, 100):
                steps = greedy_schedule(dag, P)
                when = {v: t for t, run in enumerate(steps) for v in run}
                self.assertEqual(sorted(when), list(range(t1)))     # every strand runs once
                self.assertTrue(all(len(r) <= P for r in steps))
                self.assertTrue(all(when[u] < when[v] for v in preds for u in preds[v]))
                lo, hi = bounds(t1, tinf, P)
                self.assertTrue(lo <= len(steps) <= hi, (n, P, len(steps), lo, hi))   # CLRS Theorem 26.1
            self.assertEqual(len(greedy_schedule(dag, 1)), t1)
            self.assertEqual(len(greedy_schedule(dag, t1)), tinf)  # unlimited processors reach the span

    def test_real_world_output(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        text = out.getvalue()
        self.assertIn("P-FIB(4) = 3: work T1 = 17, span Tinf = 8, parallelism = 2.125", text)
        self.assertIn("T_P = 11 steps", text)
        self.assertIn("Benchmark P-FIB(20) = 6765: work T1 = 43781, span Tinf = 40", text)
        self.assertIn("P =   16: T_P =  2751", text)
        self.assertIn("P = 1024: T_P =    72", text)


if __name__ == "__main__":
    unittest.main()
