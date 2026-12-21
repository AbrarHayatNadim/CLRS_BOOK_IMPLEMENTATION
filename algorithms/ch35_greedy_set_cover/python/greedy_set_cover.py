"""GREEDY-SET-COVER (CLRS 4th ed., Section 35.3) applied to a real problem: an electronics
assembler in Penang needs 12 component types for a new board and wants to deal with as few
distributors as possible, choosing among 7 whose catalogues overlap.

The parts are the universe X, each distributor's catalogue is a subset S in the family F, and
a set of distributors that stocks every part is a set cover. Minimum set cover is NP-hard.
GREEDY-SET-COVER(X, F): U = X, C = {}; while U is not empty, select the S in F that covers the
most still-uncovered elements, U = U - S, C = C U {S}.

Guarantee (Theorem 35.4): |C| <= H(max{|S| : S in F}) * |C*|, where H(d) = 1 + 1/2 + ... + 1/d,
so at most ln|X| + 1 times the optimum. Ties go to the set listed first in the file (same in
Java). The exact optimum C* is found by brute force over all subfamilies to report the ratio.
"""
from __future__ import annotations

import csv
from fractions import Fraction
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Set, Tuple


def greedy_set_cover(X: Set[str], F: Sequence[Set[str]], on_step: Optional[Callable] = None) -> List[int]:
    """Return the indices of the chosen sets, in the order chosen. on_step(event, i, gains, U) is optional."""
    U = set(X)                                           # CLRS: U_0 = X
    C: List[int] = []                                    # CLRS: C = {}
    while U:                                             # CLRS: while U != {}
        gains = [len(S & U) for S in F]
        best = max(range(len(F)), key=lambda i: (gains[i], -i)) if F else -1   # CLRS: select S maximising |S ∩ U|
        if best < 0 or gains[best] == 0:
            raise ValueError("the family does not cover X")
        if on_step:
            on_step("choose", best, gains, set(U))
        U -= F[best]                                     # CLRS: U = U - S
        C.append(best)                                   # CLRS: C = C U {S}
    return C


def covers(X: Set[str], F: Sequence[Set[str]], chosen: Sequence[int]) -> bool:
    got: Set[str] = set()
    for i in chosen:
        got |= F[i]
    return X <= got


def optimal_set_cover(X: Set[str], F: Sequence[Set[str]]) -> List[int]:
    """Exact minimum set cover over all 2^|F| subfamilies; the lowest bitmask among the smallest wins."""
    m = len(F)
    best = None
    for mask in range(1 << m):
        if best is not None and bin(mask).count("1") >= bin(best).count("1"):
            continue
        if covers(X, F, [i for i in range(m) if mask >> i & 1]):
            best = mask
    if best is None:
        raise ValueError("the family does not cover X")
    return [i for i in range(m) if best >> i & 1]


def harmonic(d: int) -> Fraction:
    return sum((Fraction(1, k) for k in range(1, d + 1)), Fraction(0))


def load(path: Path) -> Tuple[List[str], List[Set[str]], List[str]]:
    """Returns (supplier names, catalogues, parts in order of first appearance)."""
    names, fam, parts = [], [], []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            items = r["parts"].split(";")
            names.append(r["supplier"])
            fam.append(set(items))
            parts += [p for p in items if p not in parts]
    return names, fam, parts


def main() -> None:
    names, F, parts = load(Path(__file__).resolve().parents[1] / "data" / "suppliers.csv")
    X = set(parts)
    C = greedy_set_cover(X, F)
    opt = optimal_set_cover(X, F)
    d = max(len(S) for S in F)
    bound = harmonic(d)
    print(f"Parts needed: {len(X)}  Suppliers offered: {len(F)}")
    print("Greedy picks:", ", ".join(names[i] for i in C), f"= {len(C)}")
    print("Optimum:", ", ".join(names[i] for i in opt), f"= {len(opt)}")
    print(f"Ratio: {len(C)}/{len(opt)} = {len(C) / len(opt):.2f} (guarantee <= H({d}) = {float(bound):.2f})")


if __name__ == "__main__":
    main()
