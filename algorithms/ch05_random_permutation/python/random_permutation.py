"""Random permutation by swapping, Fisher-Yates (CLRS 4th ed., Section 5.3, RANDOMLY-PERMUTE)
applied to a real problem: an unpredictable visiting order for surprise branch audits.

RANDOMLY-PERMUTE(A, n): for i = 1..n, swap A[i] with A[RANDOM(i, n)]. Every one of the n!
orders comes out with probability exactly 1/n! (CLRS Lemma 5.4, loop invariant: before
iteration i each (i-1)-permutation is in A[1..i-1] with probability (n-i+1)!/n!). Θ(n) time.

The tempting variant "swap A[i] with A[RANDOM(1, n)]" is NOT uniform: it has n^n equally
likely choice sequences, and n^n is not divisible by n! for n > 2.

Randomness: a seeded 64-bit LCG (Knuth's MMIX constants) shared with the Java version:
    state = state * 6364136223846793005 + 1442695040888963407  (mod 2^64)
    RANDOM(lo, hi) = lo + (state >> 33) % (hi - lo + 1)
"""
from __future__ import annotations

import csv
import itertools
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

MASK = (1 << 64) - 1
SEED = 2025
CHI2_CRIT_X100 = 3517             # 95th percentile of chi-square with 23 degrees of freedom (4! - 1) = 35.17


class LCG:
    """state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64)."""

    def __init__(self, seed: int):
        self.state = seed & MASK

    def randint(self, lo: int, hi: int) -> int:
        """CLRS RANDOM(lo, hi): an integer in [lo, hi]."""
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & MASK
        return lo + (self.state >> 33) % (hi - lo + 1)


def randomly_permute(A: List, rng: LCG, on_step: Optional[Callable] = None) -> None:
    """CLRS RANDOMLY-PERMUTE (0-based): for i = 0..n-1 swap A[i] with A[RANDOM(i, n-1)].
    on_step("swap", i, j) after each swap."""
    n = len(A)
    for i in range(n):                         # CLRS: for i = 1 to n
        j = rng.randint(i, n - 1)              # CLRS: RANDOM(i, n)
        A[i], A[j] = A[j], A[i]
        if on_step:
            on_step("swap", i, j)


def naive_permute(A: List, rng: LCG) -> None:
    """The biased variant: swap A[i] with A[RANDOM(0, n-1)]. Shown only to compare."""
    n = len(A)
    for i in range(n):
        j = rng.randint(0, n - 1)
        A[i], A[j] = A[j], A[i]


def count_orders(shuffle: Callable, n: int, trials: int, rng: LCG) -> Dict[Tuple[int, ...], int]:
    """How often each of the n! orders of 0..n-1 appears in `trials` shuffles."""
    counts = {p: 0 for p in itertools.permutations(range(n))}
    for _ in range(trials):
        a = list(range(n))
        shuffle(a, rng)
        counts[tuple(a)] += 1
    return counts


def chi_square_x100(counts: Dict, trials: int) -> int:
    """Pearson chi-square statistic times 100, rounded half up, in exact integer arithmetic.
    chi2 = sum (O - E)^2 / E with E = trials / k, i.e. sum (k*O - trials)^2 / (k * trials)."""
    k = len(counts)
    num = sum((k * o - trials) ** 2 for o in counts.values())
    den = k * trials
    return (num * 100 * 2 + den) // (2 * den)


def fmt2(x100: int) -> str:
    return f"{x100 // 100}.{x100 % 100:02d}"


def load(path: Path) -> List[Tuple[str, str]]:
    with open(path, newline="") as f:
        return [(r["code"], r["branch"]) for r in csv.DictReader(f)]


def main() -> None:
    branches = load(Path(__file__).resolve().parents[1] / "data" / "branches.csv")
    rng = LCG(SEED)
    order = list(branches)
    randomly_permute(order, rng)
    print("Audit order:", " -> ".join(code for code, _ in order))
    trials = 120000
    fy = count_orders(randomly_permute, 4, trials, rng)
    nv = count_orders(naive_permute, 4, trials, rng)
    print(f"Uniformity test: {trials} shuffles of 4 items, 24 orders, expected {trials // 24} each")
    for name, c in (("RANDOMLY-PERMUTE", fy), ("Naive swap with RANDOM(1, n)", nv)):
        x = chi_square_x100(c, trials)
        verdict = "consistent with uniform" if x < CHI2_CRIT_X100 else "NOT uniform"
        print(f"  {name}: min {min(c.values())} max {max(c.values())} chi-square {fmt2(x)} "
              f"(5% critical value {fmt2(CHI2_CRIT_X100)}): {verdict}")


if __name__ == "__main__":
    main()
