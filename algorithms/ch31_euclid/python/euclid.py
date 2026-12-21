"""Euclid's algorithm (CLRS 4th ed., Section 31.2) applied to a real problem:
when do several recurring payments next fall on the same day?

EUCLID(a, b): if b == 0 return a, else return EUCLID(b, a mod b).
gcd(a, b) * lcm(a, b) = a * b, so the common cycle of two streams is
lcm(a, b) = a / gcd(a, b) * b, and the cycle of many streams is obtained by
folding: L = lcm(L, next_cycle).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple


@dataclass
class Stats:
    calls: int = 0        # invocations of EUCLID (including the final b == 0 call)
    mods: int = 0         # a mod b operations


def euclid(a: int, b: int, stats: Optional[Stats] = None, on_step: Optional[Callable] = None, depth: int = 0) -> int:
    """CLRS EUCLID(a, b) for non-negative integers. on_step(event, a, b, depth) is an optional hook:
    event "call" when EUCLID(a, b) starts, "base" when b == 0 returns a."""
    if stats:
        stats.calls += 1
    if b == 0:                                   # CLRS: if b == 0 return a
        if on_step:
            on_step("base", a, b, depth)
        return a
    if on_step:
        on_step("call", a, b, depth)
    if stats:
        stats.mods += 1
    return euclid(b, a % b, stats, on_step, depth + 1)   # CLRS: return EUCLID(b, a mod b)


def lcm(a: int, b: int, stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> int:
    """Least common multiple via gcd; divide first so intermediate values stay small."""
    if a == 0 or b == 0:
        return 0
    return a // euclid(a, b, stats, on_step) * b


def common_cycle(cycles: List[int], stats: Optional[Stats] = None,
                 on_step: Optional[Callable] = None) -> Tuple[int, List[Tuple[int, int, int, int]]]:
    """Fold lcm over the cycles. Returns (L, folds) where each fold is (L_before, cycle, gcd, L_after)."""
    L, folds = cycles[0], []
    for c in cycles[1:]:
        g = euclid(L, c, stats, on_step)
        new = L // g * c
        folds.append((L, c, g, new))
        L = new
    return L, folds


def load(path: Path) -> List[Tuple[str, int]]:
    with open(path, newline="") as f:
        return [(r["stream"], int(r["cycle_days"])) for r in csv.DictReader(f)]


def main() -> None:
    streams = load(Path(__file__).resolve().parents[1] / "data" / "payment_cycles.csv")
    st = Stats()
    L, folds = common_cycle([d for _, d in streams], st)
    for before, c, g, after in folds:
        print(f"gcd({before}, {c}) = {g}  ->  lcm = {after}")
    print(f"All {len(streams)} payment streams fall on the same day every {L} days")
    print(f"EUCLID calls: {st.calls}  mod operations: {st.mods}")


if __name__ == "__main__":
    main()
