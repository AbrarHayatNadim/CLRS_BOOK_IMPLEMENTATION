"""Randomized MAX-3-CNF satisfiability (CLRS 4th ed., Section 35.4) applied to a real problem:
a clinic drafts a Saturday roster for 6 nurses (variable Nk = true when nurse k works) and has
10 three-way rules. When no roster can satisfy every rule, or finding one is too slow, we
want to satisfy as many as possible.

The randomized algorithm sets each variable to true with probability 1/2, independently.
A clause with three distinct variables fails only when all three literals are false, with
probability (1/2)^3 = 1/8, so by linearity of expectation E[satisfied] = 7m/8. Since at most
m clauses can be satisfied, it is a randomized 8/7-approximation (Theorem 35.6).

Randomness comes from a seeded 64-bit LCG shared with the Java version:
state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64), output state >> 33,
and a coin flip is output % 2. The exact optimum is found by trying all 2^n assignments.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

MASK = (1 << 64) - 1
SEED = 35
TRIALS = 1000
Literal = Tuple[int, bool]          # (variable index, negated?)
Clause = Tuple[Literal, Literal, Literal]


class Lcg:
    """state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64); output the top 31 bits."""

    def __init__(self, seed: int) -> None:
        self.state = seed & MASK

    def next(self) -> int:
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & MASK
        return self.state >> 33

    def randint(self, lo: int, hi: int) -> int:
        """CLRS: RANDOM(lo, hi), inclusive."""
        return lo + self.next() % (hi - lo + 1)


def literal_true(lit: Literal, x: Sequence[bool]) -> bool:
    v, neg = lit
    return x[v] != neg


def satisfied(clauses: Sequence[Clause], x: Sequence[bool]) -> List[bool]:
    return [any(literal_true(l, x) for l in c) for c in clauses]


def random_assignment(n: int, rng: Lcg, on_step: Optional[Callable] = None) -> List[bool]:
    """Set each variable independently to 1 with probability 1/2 (CLRS 35.4)."""
    x = []
    for v in range(n):
        x.append(rng.randint(0, 1) == 1)
        if on_step:
            on_step("flip", v, x[v])
    return x


def max_3cnf_random(n: int, clauses: Sequence[Clause], rng: Lcg,
                    on_step: Optional[Callable] = None) -> Tuple[List[bool], int]:
    """One run of the randomized algorithm: returns (assignment, number of satisfied clauses)."""
    x = random_assignment(n, rng, on_step)
    sat = satisfied(clauses, x)
    if on_step:
        on_step("evaluate", sat, x)
    return x, sum(sat)


def expected_satisfied(clauses: Sequence[Clause]) -> float:
    """Exact expectation by linearity: a clause with k distinct variables fails with probability 2^-k."""
    return sum(1 - 0.5 ** len({v for v, _ in c}) for c in clauses)


def optimum(n: int, clauses: Sequence[Clause]) -> Tuple[List[bool], int]:
    """Exact MAX-SAT by trying all 2^n assignments (first best in 'all false first' order)."""
    best, best_x = -1, [False] * n
    for bits in product((False, True), repeat=n):
        k = sum(satisfied(clauses, bits))
        if k > best:
            best, best_x = k, list(bits)
    return best_x, best


def repeated_runs(n: int, clauses: Sequence[Clause], rng: Lcg, trials: int) -> List[int]:
    """hist[k] = number of runs that satisfied exactly k clauses."""
    hist = [0] * (len(clauses) + 1)
    for _ in range(trials):
        hist[max_3cnf_random(n, clauses, rng)[1]] += 1
    return hist


@dataclass
class Instance:
    variables: List[str]
    clauses: List[Clause]
    ids: List[str]
    rules: List[str]


def parse_literal(s: str, variables: List[str]) -> Literal:
    neg = s.startswith("!")
    name = s[1:] if neg else s
    if name not in variables:
        variables.append(name)
    return variables.index(name), neg


def load(path: Path) -> Instance:
    """Variables are numbered in order of first appearance."""
    variables: List[str] = []
    clauses, ids, rules = [], [], []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            clauses.append(tuple(parse_literal(r[k], variables) for k in ("lit1", "lit2", "lit3")))
            ids.append(r["clause"])
            rules.append(r["rule"])
    return Instance(variables, clauses, ids, rules)


def main() -> None:
    inst = load(Path(__file__).resolve().parents[1] / "data" / "roster_clauses.csv")
    n, m = len(inst.variables), len(inst.clauses)
    rng = Lcg(SEED)
    x, k = max_3cnf_random(n, inst.clauses, rng)
    print("Random roster:", " ".join(f"{v}={'T' if b else 'F'}" for v, b in zip(inst.variables, x)))
    failed = [inst.ids[i] for i, ok in enumerate(satisfied(inst.clauses, x)) if not ok]
    print(f"Satisfied: {k}/{m}  Failed: {', '.join(failed) if failed else 'none'}")
    hist = repeated_runs(n, inst.clauses, rng, TRIALS)
    total = sum(i * c for i, c in enumerate(hist))
    print(f"{TRIALS} more runs: average {total / TRIALS:.3f} satisfied (expected 7m/8 = {expected_satisfied(inst.clauses):.3f})")
    print("Histogram:", " ".join(f"{i}:{c}" for i, c in enumerate(hist) if c))
    ox, ok = optimum(n, inst.clauses)
    print("Optimum:", " ".join(f"{v}={'T' if b else 'F'}" for v, b in zip(inst.variables, ox)), f"satisfies {ok}/{m}")
    print(f"Ratio this run: {ok}/{k} = {ok / k:.3f}")
    print(f"Ratio optimum/expected: {ok}/{expected_satisfied(inst.clauses):.3f} = {ok / expected_satisfied(inst.clauses):.3f} (guarantee <= 8/7 = 1.143)")


if __name__ == "__main__":
    main()
