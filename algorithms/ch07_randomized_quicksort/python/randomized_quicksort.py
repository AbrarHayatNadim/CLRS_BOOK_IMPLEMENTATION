"""Randomized quicksort (CLRS 4th ed., Section 7.3) applied to a real problem:
a payments team re-sorts each settlement log by timestamp before reconciliation.
The log almost always arrives already in time order (with the odd late record),
which is exactly the input that drives plain last-element quicksort to Θ(n²).

RANDOMIZED-PARTITION(A, p, r): i = RANDOM(p, r); exchange A[r] with A[i];
return PARTITION(A, p, r).
RANDOMIZED-QUICKSORT(A, p, r): as QUICKSORT, but with RANDOMIZED-PARTITION.
Expected Θ(n lg n) comparisons on every input.

RANDOM(p, r) comes from a tiny seeded 64-bit linear congruential generator
(Knuth's MMIX constants) implemented identically in Python and Java, so both
languages make exactly the same "random" choices and print the same numbers.
"""
from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, TypeVar

T = TypeVar("T")
MASK = (1 << 64) - 1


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


@dataclass
class Stats:
    comparisons: int = 0
    swaps: int = 0
    partitions: int = 0


def partition(A: List[T], p: int, r: int, key: Callable[[T], object], stats: Stats,
              on_step: Optional[Callable] = None) -> int:
    """CLRS: PARTITION(A, p, r) (Lomuto, pivot A[r])."""
    x = key(A[r])
    i = p - 1
    stats.partitions += 1
    for j in range(p, r):                            # CLRS: for j = p to r - 1
        stats.comparisons += 1
        if key(A[j]) <= x:
            i += 1
            A[i], A[j] = A[j], A[i]
            stats.swaps += 1
    A[i + 1], A[r] = A[r], A[i + 1]
    stats.swaps += 1
    if on_step:
        on_step("pivot", p, r, i + 1)
    return i + 1


def randomized_partition(A: List[T], p: int, r: int, key: Callable[[T], object], stats: Stats, rng: Lcg,
                         on_step: Optional[Callable] = None) -> int:
    """CLRS: RANDOMIZED-PARTITION(A, p, r)."""
    i = rng.randint(p, r)                            # CLRS: i = RANDOM(p, r)
    if on_step:
        on_step("random", p, r, i)
    A[r], A[i] = A[i], A[r]                          # exchange A[r] with A[i]
    stats.swaps += 1
    if on_step:
        on_step("to_end", p, r, i)
    return partition(A, p, r, key, stats, on_step)


def randomized_quicksort(A: List[T], p: int = 0, r: Optional[int] = None, key: Callable[[T], object] = lambda x: x,
                         stats: Optional[Stats] = None, rng: Optional[Lcg] = None,
                         on_step: Optional[Callable] = None) -> Stats:
    """CLRS: RANDOMIZED-QUICKSORT(A, p, r). With rng=None it falls back to plain
    QUICKSORT (pivot = last element), for comparison. on_step(event, p, r, i) is optional."""
    stats = stats if stats is not None else Stats()
    if r is None:
        r = len(A) - 1
    if p < r:
        if rng is None:
            q = partition(A, p, r, key, stats, on_step)
        else:
            q = randomized_partition(A, p, r, key, stats, rng, on_step)
        randomized_quicksort(A, p, q - 1, key, stats, rng, on_step)
        randomized_quicksort(A, q + 1, r, key, stats, rng, on_step)
    elif p == r and on_step:
        on_step("single", p, r, p)
    return stats


SEED = 2


@dataclass(frozen=True)
class Record:
    time: str
    channel: str
    amount_rm: float

    @property
    def minutes(self) -> int:
        h, m = self.time.split(":")
        return int(h) * 60 + int(m)


def load(path: Path) -> List[Record]:
    with open(path, newline="") as f:
        return [Record(r["time"], r["channel"], float(r["amount_rm"])) for r in csv.DictReader(f)]


def main() -> None:
    sys.setrecursionlimit(10000)                     # plain quicksort on sorted input recurses n deep
    log = load(Path(__file__).resolve().parents[1] / "data" / "settlement_log.csv")
    plain = randomized_quicksort(list(log), key=lambda x: x.minutes)
    rs = randomized_quicksort(log, key=lambda x: x.minutes, rng=Lcg(SEED))
    print("In time order:", ", ".join(f"{x.time} {x.channel}" for x in log))
    print(f"Log of 8: randomized {rs.comparisons} comparisons vs plain {plain.comparisons}")
    big = list(range(1000))                          # a day's log that is already in order
    plain_big = randomized_quicksort(list(big))
    rand_big = randomized_quicksort(big, rng=Lcg(SEED))
    print(f"Sorted log of 1000: randomized {rand_big.comparisons} comparisons vs plain {plain_big.comparisons}")


if __name__ == "__main__":
    main()
