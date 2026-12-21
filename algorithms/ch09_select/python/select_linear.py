"""Deterministic linear-time selection (CLRS 4th ed., Section 9.3) applied to a
real problem: the 95th-percentile (p95) response time of a payment API, with a
worst-case O(n) guarantee.

SELECT(A, p, r, i), 4th-edition version:
  1. While the size of A[p..r] is not a multiple of 5, move the minimum to A[p]
     (if i == 1 it is the answer), then drop it: p = p + 1, i = i - 1.
  2. With g = (r - p + 1) / 5, the groups are the "columns"
     A[j], A[j+g], A[j+2g], A[j+3g], A[j+4g] for j = p .. p+g-1. Sort each group,
     so the group medians fill the middle fifth A[p+2g .. p+3g-1].
  3. x = SELECT on that middle fifth for its median (the median of medians).
  4. q = PARTITION-AROUND(A, p, r, x); recurse into the side holding rank i.
At least about 3/10 of the items are on each side of x, which gives
T(n) <= T(n/5) + T(7n/10) + O(n) = O(n) in the worst case.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional


@dataclass
class Stats:
    comparisons: int = 0
    calls: int = 0


def _gt(a, b, key, st):
    st.comparisons += 1
    return key(a) > key(b)


def partition_around(A: List, p: int, r: int, x, key: Callable, st: Stats) -> int:
    """CLRS PARTITION-AROUND: partition A[p..r] around element x (found by identity); returns x's index."""
    for j in range(p, r + 1):                      # locate the pivot element itself
        if A[j] is x:
            A[j], A[r] = A[r], A[j]
            break
    else:
        raise ValueError("pivot not in range")
    kx = key(x)
    i = p - 1
    for j in range(p, r):                          # Lomuto partition as in PARTITION
        st.comparisons += 1
        if key(A[j]) <= kx:
            i += 1
            A[i], A[j] = A[j], A[i]
    A[i + 1], A[r] = A[r], A[i + 1]
    return i + 1


def select(A: List, p: int, r: int, i: int, key: Callable = lambda v: v, stats: Optional[Stats] = None,
           on_step: Optional[Callable] = None, depth: int = 0, main: bool = True):
    """CLRS SELECT: the i-th smallest (1-based) element of A[p..r], worst-case linear. Rearranges A.

    on_step(event, info) is an optional hook; info holds depth, main (False inside a
    median-of-medians call), p, r, i and event-specific fields.
    """
    if not 1 <= i <= r - p + 1:
        raise ValueError("order statistic i out of range")
    st = stats if stats is not None else Stats()
    st.calls += 1

    def emit(event, **kw):
        if on_step:
            on_step(event, dict(depth=depth, main=main, p=p, r=r, i=i, **kw))

    while (r - p + 1) % 5 != 0:                    # step 1: peel off minimums
        for j in range(p + 1, r + 1):
            if _gt(A[p], A[j], key, st):
                A[p], A[j] = A[j], A[p]
        if i == 1:
            emit("found", q=p)
            return A[p]
        emit("peel", q=p)
        p += 1
        i -= 1
    g = (r - p + 1) // 5
    for j in range(p, p + g):                      # step 2: sort each group of 5 (a "column")
        idx = [j + t * g for t in range(5)]
        for a in range(1, 5):                      # insertion sort on the 5 strided slots
            b = a
            while b > 0 and _gt(A[idx[b - 1]], A[idx[b]], key, st):
                A[idx[b - 1]], A[idx[b]] = A[idx[b]], A[idx[b - 1]]
                b -= 1
    emit("groups", g=g)
    # step 3: the group medians are A[p+2g .. p+3g-1]; take their median
    x = select(A, p + 2 * g, p + 3 * g - 1, math.ceil(g / 2), key, st, on_step, depth + 1, False)
    emit("pivot", g=g, x=x)
    q = partition_around(A, p, r, x, key, st)      # step 4: partition around the pivot
    k = q - p + 1
    emit("partition", q=q, k=k)
    if i == k:
        emit("found", q=q)
        return A[q]
    if i < k:
        return select(A, p, q - 1, i, key, st, on_step, depth + 1, main)
    return select(A, q + 1, r, i - k, key, st, on_step, depth + 1, main)


def order_statistic(A: List, i: int, key: Callable = lambda v: v, stats: Optional[Stats] = None):
    """i-th smallest (1-based) of a copy of A."""
    if not A:
        raise ValueError("select from an empty list")
    B = list(A)
    return select(B, 0, len(B) - 1, i, key, stats)


def nearest_rank(n: int, pct: int) -> int:
    """Nearest-rank percentile: rank ceil(pct/100 * n), computed in integers."""
    return max(1, -(-pct * n // 100))


@dataclass(frozen=True)
class Request:
    id: str
    ms: int


def load(path: Path) -> List[Request]:
    with open(path, newline="") as f:
        return [Request(r["request"], int(r["ms"])) for r in csv.DictReader(f)]


def main() -> None:
    reqs = load(Path(__file__).resolve().parents[1] / "data" / "latency.csv")
    n = len(reqs)
    rank = nearest_rank(n, 95)
    s = Stats()
    x = order_statistic(reqs, rank, key=lambda q: q.ms, stats=s)
    print(f"p95 latency: {x.ms} ms ({x.id}), rank {rank} of {n} requests")
    print(f"Comparisons: {s.comparisons}  SELECT calls: {s.calls}")


if __name__ == "__main__":
    main()
