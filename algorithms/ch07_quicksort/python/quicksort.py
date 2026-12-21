"""Quicksort with the Lomuto partition (CLRS 4th ed., Sections 7.1-7.2) applied to a
real problem: an online shop's "sort by price: low to high" button for a page
of phone accessories.

QUICKSORT(A, p, r): if p < r, q = PARTITION(A, p, r); QUICKSORT(A, p, q-1);
QUICKSORT(A, q+1, r).
PARTITION(A, p, r) takes the last element x = A[r] as the pivot and keeps
A[p..i] <= x and A[i+1..j-1] > x while j scans left to right; finally the pivot
is exchanged into slot i+1. Average Θ(n lg n), worst case Θ(n²).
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
    swaps: int = 0
    partitions: int = 0


def partition(A: List[T], p: int, r: int, key: Callable[[T], object] = lambda x: x,
              stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> int:
    """CLRS: PARTITION(A, p, r) (Lomuto). Returns the pivot's final index q."""
    x = key(A[r])                                    # the pivot
    i = p - 1                                        # highest index in the low side
    if stats:
        stats.partitions += 1
    if on_step:
        on_step("partition", p, r, i, r)
    for j in range(p, r):                            # CLRS: for j = p to r - 1
        if stats:
            stats.comparisons += 1
        small = key(A[j]) <= x
        if on_step:
            on_step("compare", p, r, i, j, small)
        if small:
            i += 1
            A[i], A[j] = A[j], A[i]                  # exchange A[i] with A[j]
            if stats:
                stats.swaps += 1
            if on_step:
                on_step("swap", p, r, i, j)
    A[i + 1], A[r] = A[r], A[i + 1]                  # exchange A[i+1] with A[r]: pivot into place
    if stats:
        stats.swaps += 1
    if on_step:
        on_step("pivot", p, r, i + 1, r)
    return i + 1


def quicksort(A: List[T], p: int = 0, r: Optional[int] = None, key: Callable[[T], object] = lambda x: x,
              stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> None:
    """CLRS: QUICKSORT(A, p, r). Sort A[p..r] in place, ascending by key.
    on_step(event, p, r, i, j, *extra) is an optional hook for the animation."""
    if r is None:
        r = len(A) - 1
    if p < r:
        q = partition(A, p, r, key, stats, on_step)
        quicksort(A, p, q - 1, key, stats, on_step)
        quicksort(A, q + 1, r, key, stats, on_step)
    elif p == r and on_step:
        on_step("single", p, r, p, p)


@dataclass(frozen=True)
class Product:
    name: str
    price_rm: int


def load(path: Path) -> List[Product]:
    with open(path, newline="") as f:
        return [Product(r["product"], int(r["price_rm"])) for r in csv.DictReader(f)]


def main() -> None:
    items = load(Path(__file__).resolve().parents[1] / "data" / "products.csv")
    s = Stats()
    quicksort(items, key=lambda x: x.price_rm, stats=s)
    print("Low to high:", ", ".join(f"{x.name} RM{x.price_rm}" for x in items))
    print(f"Comparisons: {s.comparisons}  Swaps: {s.swaps}  Partitions: {s.partitions}")


if __name__ == "__main__":
    main()
