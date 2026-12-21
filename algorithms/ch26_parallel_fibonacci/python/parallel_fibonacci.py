"""P-FIB, fork-join parallel Fibonacci (CLRS 4th ed., Section 26.1), applied to a real problem:
deciding how many cores a fork-join job can use before extra cores stop paying off.

P-FIB(n): if n <= 1 return n; x = spawn P-FIB(n-1); y = P-FIB(n-2); sync; return x + y.

Real parallel execution is not needed to analyse it. We run P-FIB sequentially and record its
computation DAG (CLRS 26.1): every maximal run of instructions without spawn, call, sync or
return is one *strand* (a vertex) costing one time unit. An instance with n >= 2 has three strands:
  A  "spawn"  : test n, spawn P-FIB(n-1)          (spawn edge to the child, continuation edge to B)
  B  "call"   : call P-FIB(n-2)                    (call edge to the child)
  C  "sync"   : after sync, return x + y           (return edges from both children end here)
A base case (n <= 1) is a single strand. Then
  work  T1   = number of strands            = 4 F(n+1) - 3
  span  Tinf = longest path, in strands     = 2n for n >= 2 (1 for n <= 1)
  parallelism = T1 / Tinf.
A greedy scheduler (CLRS Theorem 26.1) on P processors finishes in T_P <= T1/P + Tinf steps.
We simulate one: each step runs min(P, #ready) ready strands, lowest strand id first.
"""
from __future__ import annotations

import heapq
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple


@dataclass
class Strand:
    id: int
    n: int          # argument of the P-FIB instance this strand belongs to
    kind: str       # "spawn" (A), "call" (B), "sync" (C) or "leaf" (base case)
    depth: int      # recursion depth of the instance


@dataclass
class Dag:
    strands: List[Strand] = field(default_factory=list)
    edges: List[Tuple[int, int, str]] = field(default_factory=list)   # (u, v, "spawn"|"call"|"cont"|"return")

    def add(self, n: int, kind: str, depth: int) -> int:
        self.strands.append(Strand(len(self.strands), n, kind, depth))
        return len(self.strands) - 1


def p_fib(n: int, dag: Optional[Dag] = None, depth: int = 0,
          on_step: Optional[Callable] = None) -> Tuple[int, int, int]:
    """Run P-FIB(n) serially, recording its DAG. Returns (F(n), first strand id, last strand id).
    on_step(event, strand) is an optional hook called as each strand is created."""
    if dag is None:
        dag = Dag()
    if n <= 1:                                          # CLRS: if n <= 1 return n
        s = dag.add(n, "leaf", depth)
        if on_step:
            on_step("strand", dag.strands[s])
        return n, s, s
    a = dag.add(n, "spawn", depth)                      # CLRS: x = spawn P-FIB(n - 1)
    if on_step:
        on_step("strand", dag.strands[a])
    x, f1, l1 = p_fib(n - 1, dag, depth + 1, on_step)
    dag.edges.append((a, f1, "spawn"))
    b = dag.add(n, "call", depth)                       # CLRS: y = P-FIB(n - 2), runs alongside the spawned child
    dag.edges.append((a, b, "cont"))
    if on_step:
        on_step("strand", dag.strands[b])
    y, f2, l2 = p_fib(n - 2, dag, depth + 1, on_step)
    dag.edges.append((b, f2, "call"))
    c = dag.add(n, "sync", depth)                       # CLRS: sync; return x + y
    dag.edges.append((l1, c, "return"))
    dag.edges.append((l2, c, "return"))
    if on_step:
        on_step("strand", dag.strands[c])
    return x + y, a, c


def build(n: int) -> Tuple[int, Dag]:
    dag = Dag()
    value, _, _ = p_fib(n, dag)
    return value, dag


def work(dag: Dag) -> int:
    """T1: total strands (unit cost each)."""
    return len(dag.strands)


def span_path(dag: Dag) -> List[int]:
    """A longest path (critical path). Every edge goes from a lower to a higher id, so id order is topological."""
    m = len(dag.strands)
    preds: List[List[int]] = [[] for _ in range(m)]
    for u, v, _ in dag.edges:
        preds[v].append(u)
    best, back = [1] * m, [-1] * m
    for v in range(m):
        for u in preds[v]:
            if best[u] + 1 > best[v]:
                best[v], back[v] = best[u] + 1, u
    v = max(range(m), key=lambda i: (best[i], -i)) if m else -1
    path = []
    while v != -1:
        path.append(v)
        v = back[v]
    return path[::-1]


def span(dag: Dag) -> int:
    """Tinf: number of strands on a longest path."""
    return len(span_path(dag))


def fib(n: int) -> int:
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def work_formula(n: int) -> int:
    return 4 * fib(n + 1) - 3


def span_formula(n: int) -> int:
    return 1 if n <= 1 else 2 * n


def greedy_schedule(dag: Dag, P: int) -> List[List[int]]:
    """Simulate a greedy scheduler: at each step run up to P ready strands (lowest id first).
    Returns the list of steps, each the ids run in that step. len(result) = T_P."""
    if P < 1:
        raise ValueError("need at least one processor")
    m = len(dag.strands)
    succ: List[List[int]] = [[] for _ in range(m)]
    indeg = [0] * m
    for u, v, _ in dag.edges:
        succ[u].append(v)
        indeg[v] += 1
    ready = [v for v in range(m) if indeg[v] == 0]
    heapq.heapify(ready)
    steps: List[List[int]] = []
    while ready:
        run = [heapq.heappop(ready) for _ in range(min(P, len(ready)))]   # complete or incomplete step
        steps.append(run)
        for u in run:
            for v in succ[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    heapq.heappush(ready, v)
    return steps


def bounds(t1: int, tinf: int, P: int) -> Tuple[int, int]:
    """Integer bounds on T_P for a greedy scheduler: max(ceil(T1/P), Tinf) <= T_P <= floor(T1/P) + Tinf."""
    return max(-(-t1 // P), tinf), t1 // P + tinf


def main(path: Optional[str] = None) -> None:
    cfg = json.loads(Path(path or Path(__file__).resolve().parents[1] / "data" / "job.json").read_text())
    n, P = cfg["demo_n"], cfg["demo_processors"]
    value, dag = build(n)
    t1, tinf = work(dag), span(dag)
    tp = len(greedy_schedule(dag, P))
    print(f"P-FIB({n}) = {value}: work T1 = {t1}, span Tinf = {tinf}, parallelism = {t1 / tinf:.3f}")
    lo, hi = bounds(t1, tinf, P)
    print(f"Greedy on P = {P}: T_P = {tp} steps; lower bound max(ceil(T1/P), Tinf) = {lo}, "
          f"upper bound floor(T1/P + Tinf) = {hi}")
    n = cfg["bench_n"]
    value, dag = build(n)
    t1, tinf = work(dag), span(dag)
    print(f"Benchmark P-FIB({n}) = {value}: work T1 = {t1}, span Tinf = {tinf}, parallelism = {t1 / tinf:.1f}")
    for P in cfg["processors"]:
        tp = len(greedy_schedule(dag, P))
        lo, hi = bounds(t1, tinf, P)
        print(f"P = {P:4d}: T_P = {tp:5d}  bounds [{lo:5d}, {hi:5d}]  speedup = {t1 / tp:7.2f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
