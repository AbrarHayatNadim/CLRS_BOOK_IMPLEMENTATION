"""Heapsort (CLRS 4th ed., Chapter 6, Sections 6.2-6.4) applied to a real problem:
a vaccine cold-chain data logger sorts its last 8 fridge temperatures in place
before upload, so it can report the minimum, median and maximum and count
excursions outside the safe 2-8 °C range.

MAX-HEAPIFY(A, i) lets A[i] sink until it is larger than both children.
BUILD-MAX-HEAP(A, n) calls MAX-HEAPIFY bottom-up on every internal node.
HEAPSORT(A, n) repeatedly swaps the maximum A[1] to the end, shrinks the heap
and restores it with MAX-HEAPIFY. Θ(n lg n) worst case, Θ(1) extra space.
Indices are 0-based: LEFT(i) = 2i+1, RIGHT(i) = 2i+2 (CLRS 1-based: 2i, 2i+1).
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


def left(i: int) -> int:      # CLRS: LEFT(i) = 2i
    return 2 * i + 1


def right(i: int) -> int:     # CLRS: RIGHT(i) = 2i + 1
    return 2 * i + 2


def parent(i: int) -> int:    # CLRS: PARENT(i) = floor(i / 2)
    return (i - 1) // 2


def max_heapify(A: List[T], heap_size: int, i: int, key: Callable[[T], object] = lambda x: x,
                stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> None:
    """CLRS: MAX-HEAPIFY(A, i). Let A[i] sink until the subtree rooted at i is a max-heap."""
    l, r = left(i), right(i)
    largest = i
    if l < heap_size:
        if stats:
            stats.comparisons += 1
        if key(A[l]) > key(A[largest]):
            largest = l
    if r < heap_size:
        if stats:
            stats.comparisons += 1
        if key(A[r]) > key(A[largest]):
            largest = r
    if on_step and l < heap_size:
        on_step("compare", i, largest, heap_size)
    if largest != i:
        A[i], A[largest] = A[largest], A[i]          # exchange A[i] with A[largest]
        if stats:
            stats.swaps += 1
        if on_step:
            on_step("swap", i, largest, heap_size)
        max_heapify(A, heap_size, largest, key, stats, on_step)


def build_max_heap(A: List[T], key: Callable[[T], object] = lambda x: x,
                   stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> None:
    """CLRS: BUILD-MAX-HEAP(A, n). Heapify internal nodes from the last one up to the root."""
    n = len(A)
    for i in range(n // 2 - 1, -1, -1):              # CLRS: for i = floor(n/2) downto 1
        if on_step:
            on_step("build", i, i, n)
        max_heapify(A, n, i, key, stats, on_step)
    if on_step:
        on_step("built", 0, 0, n)


def heapsort(A: List[T], key: Callable[[T], object] = lambda x: x,
             stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> None:
    """CLRS: HEAPSORT(A, n). Sort A in place, ascending by key.
    on_step(event, i, j, heap_size) is an optional hook for the animation."""
    build_max_heap(A, key, stats, on_step)
    for i in range(len(A) - 1, 0, -1):               # CLRS: for i = n downto 2
        A[0], A[i] = A[i], A[0]                      # move the current maximum to its final slot
        if stats:
            stats.swaps += 1
        if on_step:
            on_step("extract", 0, i, i)
        max_heapify(A, i, 0, key, stats, on_step)    # heap size is now i
    if on_step:
        on_step("sorted", 0, 0, 0)


def is_max_heap(A: List[T], heap_size: int, key: Callable[[T], object] = lambda x: x) -> bool:
    return all(key(A[parent(c)]) >= key(A[c]) for c in range(1, heap_size))


@dataclass(frozen=True)
class Reading:
    time: str
    temp_c: float


def load(path: Path) -> List[Reading]:
    with open(path, newline="") as f:
        return [Reading(r["time"], float(r["temp_c"])) for r in csv.DictReader(f)]


def summary(readings: List[Reading]) -> dict:
    """Sort in place and report what the logger uploads."""
    s = Stats()
    heapsort(readings, key=lambda r: r.temp_c, stats=s)
    n = len(readings)
    t = [r.temp_c for r in readings]
    median = t[n // 2] if n % 2 else (t[n // 2 - 1] + t[n // 2]) / 2
    excursions = [r for r in readings if r.temp_c < 2.0 or r.temp_c > 8.0]
    return {"stats": s, "min": t[0], "median": median, "max": t[-1], "excursions": excursions}


def main() -> None:
    readings = load(Path(__file__).resolve().parents[1] / "data" / "fridge_log.csv")
    out = summary(readings)
    print("Sorted (deg C):", ", ".join(f"{r.temp_c:.1f}" for r in readings))
    print(f"Min {out['min']:.1f}  Median {out['median']:.1f}  Max {out['max']:.1f}")
    print("Excursions outside 2-8 deg C:", ", ".join(f"{r.time} {r.temp_c:.1f}" for r in out["excursions"]) or "none")
    print(f"Comparisons: {out['stats'].comparisons}  Swaps: {out['stats'].swaps}")


if __name__ == "__main__":
    main()
