"""Randomized select (CLRS 4th ed., Section 9.2) applied to a real problem:
the median asking price of condo listings, without sorting them.

RANDOMIZED-SELECT(A, p, r, i) returns the i-th smallest element of A[p..r]:
partition around a random pivot (RANDOMIZED-PARTITION, Section 7.3), then
recurse into the one side that contains the answer. Expected time Theta(n).

The random pivots come from a small seeded 64-bit linear congruential
generator (Knuth's MMIX constants) so that Python and Java make exactly the
same choices and print the same counts.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional

MASK = (1 << 64) - 1
SEED = 2030                                     # fixed seed: same pivots in Python and Java


class LCG:
    """state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64)."""

    def __init__(self, seed: int):
        self.state = seed & MASK

    def randint(self, lo: int, hi: int) -> int:
        """Uniform-ish integer in [lo, hi] (CLRS RANDOM(lo, hi))."""
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & MASK
        return lo + (self.state >> 33) % (hi - lo + 1)


@dataclass
class Stats:
    comparisons: int = 0
    partitions: int = 0


def partition(A: List, p: int, r: int, key: Callable, st: Stats) -> int:
    """CLRS PARTITION (Lomuto): pivot x = A[r]; returns its final index q."""
    x = key(A[r])
    i = p - 1
    for j in range(p, r):
        st.comparisons += 1
        if key(A[j]) <= x:
            i += 1
            A[i], A[j] = A[j], A[i]
    A[i + 1], A[r] = A[r], A[i + 1]
    return i + 1


def randomized_partition(A: List, p: int, r: int, key: Callable, st: Stats, rng: LCG,
                         on_step: Optional[Callable] = None) -> int:
    i = rng.randint(p, r)                       # CLRS: i = RANDOM(p, r)
    if on_step:
        on_step("pivot", p, r, i)
    A[r], A[i] = A[i], A[r]
    st.partitions += 1
    q = partition(A, p, r, key, st)
    if on_step:
        on_step("partition", p, r, q)
    return q


def randomized_select(A: List, p: int, r: int, i: int, key: Callable = lambda x: x,
                      stats: Optional[Stats] = None, rng: Optional[LCG] = None,
                      on_step: Optional[Callable] = None):
    """CLRS RANDOMIZED-SELECT: the i-th smallest (i is 1-based) of A[p..r]. Rearranges A."""
    if not 1 <= i <= r - p + 1:
        raise ValueError("order statistic i out of range")
    st = stats if stats is not None else Stats()
    rng = rng if rng is not None else LCG(SEED)
    if p == r:                                  # one element: it is the answer
        if on_step:
            on_step("found", p, r, p)
        return A[p]
    q = randomized_partition(A, p, r, key, st, rng, on_step)
    k = q - p + 1                               # pivot is the k-th smallest of A[p..r]
    if i == k:
        if on_step:
            on_step("found", p, r, q)
        return A[q]
    if i < k:
        return randomized_select(A, p, q - 1, i, key, st, rng, on_step)
    return randomized_select(A, q + 1, r, i - k, key, st, rng, on_step)


def select(A: List, i: int, key: Callable = lambda x: x, seed: int = SEED, stats: Optional[Stats] = None,
           on_step: Optional[Callable] = None):
    """i-th smallest (1-based) of a copy of A."""
    B = list(A)
    if not B:
        raise ValueError("select from an empty list")
    return randomized_select(B, 0, len(B) - 1, i, key, stats, LCG(seed), on_step)


@dataclass(frozen=True)
class Listing:
    id: str
    area: str
    price_k: int


def load(path: Path) -> List[Listing]:
    with open(path, newline="") as f:
        return [Listing(r["listing"], r["area"], int(r["price_k"])) for r in csv.DictReader(f)]


def main() -> None:
    listings = load(Path(__file__).resolve().parents[1] / "data" / "listings.csv")
    n = len(listings)
    m = (n + 1) // 2                            # lower median
    s = Stats()
    med = select(listings, m, key=lambda x: x.price_k, stats=s)
    print(f"Median asking price: RM {med.price_k}k ({med.id}, {med.area}), {m}th of {n} listings")
    print(f"Partitions: {s.partitions}  Comparisons: {s.comparisons}")


if __name__ == "__main__":
    main()
