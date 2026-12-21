"""Systems of difference constraints solved with Bellman-Ford (CLRS 4th ed., Section 22.4),
applied to a real problem: timing a bank's overnight batch jobs under "at least / at most
k minutes apart" rules.

Each rule is a constraint x_j - x_i <= b on job start times. The constraint graph has a vertex
v_i per variable plus an extra source v_0, an edge (v_i, v_j) of weight b for each constraint,
and an edge (v_0, v_i) of weight 0 for every variable. CLRS Theorem 22.9: if the graph has no
negative cycle, x_i = delta(v_0, v_i) is a feasible solution; if it has one, the system is
infeasible. BELLMAN-FORD from v_0 decides which, in O(V E) = O(n^2 + n m) time.

Shared conventions with the Java version, so both print identical results: variables are
numbered 1..n by first appearance in the file (v_0 is the source); the edges are the n edges
(v_0, v_i) in variable order, then one edge per constraint in file order, and every pass
relaxes them in that order. All numbers are integers (minutes).
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

INF = math.inf
Edge = Tuple[int, int, int]                       # (u, v, w)
Constraint = Tuple[int, int, int]                 # (j, i, b) means x_j - x_i <= b, variables numbered from 1


def initialize_single_source(n: int, s: int):
    """CLRS: INITIALIZE-SINGLE-SOURCE(G, s)."""
    d: List[float] = [INF] * n
    pi: List[Optional[int]] = [None] * n
    d[s] = 0
    return d, pi


def relax(u: int, v: int, w: int, d, pi) -> bool:
    """CLRS: RELAX(u, v, w). Returns True if v.d improved."""
    if d[u] + w < d[v]:
        d[v] = d[u] + w
        pi[v] = u
        return True
    return False


def bellman_ford(n: int, edges: List[Edge], s: int, on_step: Optional[Callable] = None):
    """CLRS BELLMAN-FORD. Returns (ok, d, pi); ok is False iff a negative cycle is reachable from s.
    on_step(event, info, d, pi): 'init', 'relax' (info = (pass, k, improved)), 'pass' (info = pass),
    'check' (info = index of the first violating edge, or None)."""
    d, pi = initialize_single_source(n, s)
    if on_step:
        on_step("init", None, d, pi)
    for p in range(1, n):                         # CLRS: for i = 1 to |G.V| - 1
        for k, (u, v, w) in enumerate(edges):
            improved = relax(u, v, w, d, pi)
            if on_step:
                on_step("relax", (p, k, improved), d, pi)
        if on_step:
            on_step("pass", p, d, pi)
    for k, (u, v, w) in enumerate(edges):         # CLRS: check pass
        if d[u] + w < d[v]:
            if on_step:
                on_step("check", k, d, pi)
            return False, d, pi
    if on_step:
        on_step("check", None, d, pi)
    return True, d, pi


def find_negative_cycle(n: int, edges: List[Edge], d, pi) -> Optional[List[int]]:
    """After BELLMAN-FORD returned FALSE: relax once more (on copies), step back n times along pi
    from the last relaxed vertex, then list the cycle forward, starting at its smallest vertex."""
    d, pi = list(d), list(pi)
    x = None
    for u, v, w in edges:
        if relax(u, v, w, d, pi):
            x = v
    if x is None:
        return None
    for _ in range(n):
        x = pi[x]
    cyc, y = [x], pi[x]
    while y != x:
        cyc.append(y)
        y = pi[y]
    cyc.reverse()
    m = cyc.index(min(cyc))
    return cyc[m:] + cyc[:m]


def constraint_graph(n_vars: int, cons: List[Constraint]) -> Tuple[int, List[Edge]]:
    """CLRS constraint graph: vertices v_0..v_n; edges (v_0, v_i, 0), then (v_i, v_j, b) per constraint."""
    edges = [(0, i, 0) for i in range(1, n_vars + 1)]
    edges += [(i, j, b) for j, i, b in cons]
    return n_vars + 1, edges


def solve(n_vars: int, cons: List[Constraint], on_step: Optional[Callable] = None):
    """Returns (feasible, x, cycle): x[1..n] = delta(v_0, v_i) (x[0] unused) when feasible,
    otherwise a negative cycle of the constraint graph (a set of contradictory constraints)."""
    n, edges = constraint_graph(n_vars, cons)
    ok, d, pi = bellman_ford(n, edges, 0, on_step)
    if ok:
        return True, d, None
    return False, None, find_negative_cycle(n, edges, d, pi)


# ------------------------------------------------------------------ real problem
@dataclass
class Batch:
    jobs: List[str] = field(default_factory=lambda: ["v0"])       # index 0 is the extra source v_0
    cons: List[Constraint] = field(default_factory=list)
    rules: List[str] = field(default_factory=list)

    def var(self, name: str) -> int:
        if name not in self.jobs:
            self.jobs.append(name)
        return self.jobs.index(name)


def load(path: Path) -> Batch:
    b = Batch()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):                # row: x, y, b, rule  means  x - y <= b
            j, i = b.var(r["x"]), b.var(r["y"])
            b.cons.append((j, i, int(r["b"])))
            b.rules.append(r["rule"])
    return b


def clock(start_minutes: int, offset: int) -> str:
    t = (start_minutes + offset) % (24 * 60)
    return f"{t // 60:02d}:{t % 60:02d}"


def main() -> None:
    b = load(Path(__file__).resolve().parents[1] / "data" / "batch_constraints.csv")
    n = len(b.jobs) - 1
    _, edges = constraint_graph(n, b.cons)
    print(f"Jobs: {n}, constraints: {len(b.cons)} (constraint graph: {n + 1} vertices, {len(edges)} edges)")
    ok, x, cyc = solve(n, b.cons)
    if not ok:
        print("Feasible: no; contradictory cycle: " + " -> ".join(b.jobs[v] for v in cyc + cyc[:1]))
        return
    print("Feasible: yes")
    print("Bellman-Ford solution x = d: " + ", ".join(f"{b.jobs[v]} {x[v]}" for v in range(1, n + 1)))
    shift = -min(x[1:])                            # adding a constant keeps every difference, so start at 0
    print(f"Shifted by +{shift}: " + ", ".join(f"{b.jobs[v]} {x[v] + shift}" for v in range(1, n + 1)))
    order = sorted(range(1, n + 1), key=lambda v: (x[v], v))
    print("Schedule from 22:00: " + ", ".join(f"{b.jobs[v]} {clock(22 * 60, x[v] + shift)}" for v in order))


if __name__ == "__main__":
    main()
