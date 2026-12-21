"""Modular linear equation solver (CLRS 4th ed., Section 31.4) applied to real problems:
reconciling fee totals and calendar questions of the form  a*x = b (mod n).

MODULAR-LINEAR-EQUATION-SOLVER(a, b, n):
    (d, x', y') = EXTENDED-EUCLID(a, n)
    if d divides b:
        x0 = x' * (b/d) mod n
        for i = 0 to d-1: print (x0 + i*(n/d)) mod n
    else print "no solutions"
Corollary 31.21-31.22: there are exactly d solutions modulo n when d | b, none otherwise.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Row = Tuple[int, int, int, int, int, int]       # (a, b, floor(a/b) or -1, gcd, x, y) for one EXTENDED-EUCLID call


def extended_euclid(a: int, b: int, rows: Optional[List[Row]] = None, depth: int = 0) -> Tuple[int, int, int]:
    """CLRS EXTENDED-EUCLID(a, b) -> (d, x, y) with d = gcd(a, b) = a*x + b*y.
    If rows is given, rows[k] records the k-th call (top call first)."""
    if rows is not None and depth == 0:
        rows.clear()
    if rows is not None:
        rows.append((a, b, a // b if b else -1, 0, 0, 0))
    if b == 0:
        res = (a, 1, 0)
    else:
        d1, x1, y1 = extended_euclid(b, a % b, rows, depth + 1)
        res = (d1, y1, x1 - (a // b) * y1)
    if rows is not None:
        rows[depth] = rows[depth][:3] + res
    return res


@dataclass
class Solution:
    a: int
    b: int
    n: int
    d: int
    x_prime: int
    x0: Optional[int]
    xs: List[int] = field(default_factory=list)
    rows: List[Row] = field(default_factory=list)


def modular_linear_equation_solver(a: int, b: int, n: int, on_step: Optional[Callable] = None) -> Solution:
    """All solutions x in [0, n) of a*x = b (mod n), in CLRS output order. n must be positive.
    on_step(event, sol) is called with event "euclid", "check", "x0" and "solution"."""
    if n <= 0:
        raise ValueError("modulus must be positive")
    a, b = a % n, b % n
    rows: List[Row] = []
    d, xp, _ = extended_euclid(a, n, rows)            # CLRS: (d, x', y') = EXTENDED-EUCLID(a, n)
    sol = Solution(a, b, n, d, xp, None, [], rows)
    if on_step:
        on_step("euclid", sol)
        on_step("check", sol)
    if b % d != 0:                                    # CLRS: else print "no solutions"
        return sol
    sol.x0 = xp * (b // d) % n                        # CLRS: x0 = x'(b/d) mod n
    if on_step:
        on_step("x0", sol)
    for i in range(d):                                # CLRS: for i = 0 to d - 1
        sol.xs.append((sol.x0 + i * (n // d)) % n)
        if on_step:
            on_step("solution", sol)
    return sol


@dataclass(frozen=True)
class Case:
    name: str
    question: str
    a: int
    b: int
    n: int


def load(path: Path) -> List[Case]:
    with open(path, newline="") as f:
        return [Case(r["case"], r["question"], int(r["a"]), int(r["b"]), int(r["n"])) for r in csv.DictReader(f)]


def describe(c: Case, sol: Solution) -> str:
    head = f"{c.name}: {c.a}x = {c.b} (mod {c.n}), d = gcd({c.a % c.n}, {c.n}) = {sol.d}"
    if not sol.xs:
        return f"{head}: {sol.d} does not divide {c.b % c.n}, no solutions"
    return f"{head}: x = " + ", ".join(map(str, sorted(sol.xs))) + f" (mod {c.n})"


def main() -> None:
    cases = load(Path(__file__).resolve().parents[1] / "data" / "congruences.csv")
    total = 0
    for c in cases:
        sol = modular_linear_equation_solver(c.a, c.b, c.n)
        total += len(sol.xs)
        print(describe(c, sol))
    print(f"Equations: {len(cases)}  solutions in total: {total}")


if __name__ == "__main__":
    main()
