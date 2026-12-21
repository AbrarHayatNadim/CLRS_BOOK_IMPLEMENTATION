"""Simultaneous minimum and maximum (CLRS 4th ed., Section 9.1) applied to a
real problem: a stock's intraday low and high from a day's price ticks.

Finding the minimum alone (CLRS MINIMUM) needs n - 1 comparisons, and the
maximum another n - 1. Processing the input in pairs needs at most
3*floor(n/2): compare the two items of a pair with each other first, then the
smaller with the current minimum and the larger with the current maximum.
That is 3 comparisons per 2 items instead of 4.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple


@dataclass
class Stats:
    comparisons: int = 0


def min_max(A: Sequence, key: Callable = lambda x: x, stats: Optional[Stats] = None,
            on_step: Optional[Callable] = None) -> Tuple[int, int]:
    """Return (index of a minimum, index of a maximum) of A using at most 3*floor(n/2) comparisons.

    on_step(event, i, j, lo, hi) is an optional hook: events "init", "pair", "min", "max".
    """
    n = len(A)
    if n == 0:
        raise ValueError("min_max of an empty sequence")
    st = stats if stats is not None else Stats()

    def less(a, b):                         # every key comparison goes through here
        st.comparisons += 1
        return key(A[a]) < key(A[b])

    if n % 2 == 1:                          # odd n: first item is both min and max so far
        lo = hi = 0
        start = 1
    else:                                   # even n: one comparison sets up min and max
        if less(1, 0):
            lo, hi = 1, 0
        else:
            lo, hi = 0, 1
        start = 2
    if on_step:
        on_step("init", 0, start - 1, lo, hi)
    for i in range(start, n - 1, 2):        # the remaining items, two at a time
        if less(i + 1, i):                  # 1: compare the pair with each other
            small, large = i + 1, i
        else:
            small, large = i, i + 1
        if on_step:
            on_step("pair", small, large, lo, hi)
        if less(small, lo):                 # 2: smaller one can only be a new minimum
            lo = small
        if on_step:
            on_step("min", small, large, lo, hi)
        if less(hi, large):                 # 3: larger one can only be a new maximum
            hi = large
        if on_step:
            on_step("max", small, large, lo, hi)
    return lo, hi


def naive_comparisons(n: int) -> int:
    """Comparisons used by MINIMUM followed by a separate MAXIMUM scan."""
    return 2 * (n - 1) if n > 0 else 0


@dataclass(frozen=True)
class Tick:
    time: str
    price: float


def load(path: Path) -> List[Tick]:
    with open(path, newline="") as f:
        return [Tick(r["time"], float(r["price"])) for r in csv.DictReader(f)]


def main() -> None:
    ticks = load(Path(__file__).resolve().parents[1] / "data" / "ticks.csv")
    s = Stats()
    lo, hi = min_max(ticks, key=lambda t: t.price, stats=s)
    print(f"Low: RM {ticks[lo].price:.2f} at {ticks[lo].time}  High: RM {ticks[hi].price:.2f} at {ticks[hi].time}")
    print(f"Comparisons: {s.comparisons} (separate scans: {naive_comparisons(len(ticks))})")


if __name__ == "__main__":
    main()
