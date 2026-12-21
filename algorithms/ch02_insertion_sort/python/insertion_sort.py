"""Insertion sort (CLRS 4th ed., Section 2.1) applied to a real problem:
keeping a trader's watch list ranked by today's price change, best first.

INSERTION-SORT(A, n): for i = 2..n, take key = A[i] and shift larger
elements of the sorted prefix A[1..i-1] one place right until key fits.
Here the order is descending by change_pct, and the sort is stable.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, TypeVar

T = TypeVar("T")


@dataclass
class Stats:
    comparisons: int = 0
    shifts: int = 0


def insertion_sort(A: List[T], key: Callable[[T], object] = lambda x: x, reverse: bool = False,
                   stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> None:
    """Sort A in place. reverse=True sorts largest first. on_step(event, i, j) is an optional hook."""
    before = (lambda a, b: a > b) if reverse else (lambda a, b: a < b)
    for i in range(1, len(A)):                 # CLRS: for i = 2 to n
        item = A[i]
        k = key(item)
        j = i - 1
        if on_step:
            on_step("pick", i, j)
        while j >= 0:
            if stats:
                stats.comparisons += 1
            if not before(k, key(A[j])):       # A[j] is not after key: stop (keeps ties stable)
                break
            A[j + 1] = A[j]                    # shift A[j] one place right
            if stats:
                stats.shifts += 1
            if on_step:
                on_step("shift", i, j)
            j -= 1
        A[j + 1] = item                        # drop the key into its slot
        if on_step:
            on_step("insert", i, j + 1)


@dataclass(frozen=True)
class Quote:
    ticker: str
    change_pct: float


def load(path: Path) -> List[Quote]:
    with open(path, newline="") as f:
        return [Quote(r["ticker"], float(r["change_pct"])) for r in csv.DictReader(f)]


def main() -> None:
    quotes = load(Path(__file__).resolve().parents[1] / "data" / "watchlist.csv")
    ranked = list(quotes)
    s = Stats()
    insertion_sort(ranked, key=lambda q: q.change_pct, reverse=True, stats=s)
    print("Ranked:", ", ".join(f"{q.ticker} {q.change_pct:+.1f}%" for q in ranked))
    print(f"Comparisons: {s.comparisons}  Shifts: {s.shifts}")


if __name__ == "__main__":
    main()
