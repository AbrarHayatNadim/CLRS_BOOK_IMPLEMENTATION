"""P-MERGE-SORT with P-MERGE (CLRS 4th ed., Section 26.3), applied to a real problem: putting the log events
of a payment gateway, written by two servers out of order, back into time order on a multi-core machine.

P-MERGE-SORT(A, p, r): if p >= r return; q = floor((p + r)/2);
    spawn P-MERGE-SORT(A, p, q); P-MERGE-SORT(A, q + 1, r); sync; P-MERGE(A, p, q, r).
P-MERGE(A, p, q, r): B = new array of r - p + 1 slots; P-MERGE-AUX(A, p, q, q + 1, r, B, 0);
    parallel for i: A[p + i] = B[i].
P-MERGE-AUX(A, p1, r1, p2, r2, B, p3): merge sorted A[p1..r1] and A[p2..r2] into B[p3..]:
    if both empty return; make A[p1..r1] the longer run (swap the runs if needed);
    q1 = floor((p1 + r1)/2); x = A[q1]; q2 = FIND-SPLIT-POINT(A, p2, r2, x) (first index with x <= A[q2]);
    q3 = p3 + (q1 - p1) + (q2 - p2); B[q3] = x;
    spawn P-MERGE-AUX(A, p1, q1 - 1, p2, q2 - 1, B, p3); P-MERGE-AUX(A, q1 + 1, r1, q2, r2, B, q3 + 1); sync.

The code runs serially but returns the exact work and span of the computation DAG under this unit-cost model:
  * each procedure instance's own strand costs 1, plus 1 per iteration of FIND-SPLIT-POINT's binary search;
  * spawned/called children run in parallel: span = own + max(children), work = own + sum(children);
  * the copy-back parallel for over m elements costs work 2m - 1 and span ceil(lg m) + 1.
CLRS bounds: P-MERGE has span Theta(lg^2 n), P-MERGE-SORT has work Theta(n lg n), span Theta(lg^3 n),
parallelism Theta(n / lg^2 n). Indices are 0-based. P-MERGE is not stable (runs may be swapped).
"""
from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Cost = Tuple[int, int]                     # (work, span)
MASK = (1 << 64) - 1


def ceil_lg(m: int) -> int:
    return (m - 1).bit_length() if m > 1 else 0


def find_split_point(A: List, p: int, r: int, x) -> Tuple[int, int]:
    """CLRS FIND-SPLIT-POINT: first index q in p..r+1 with x <= A[q] (A[p..r] sorted). Returns (q, iterations)."""
    low, high, it = p, r + 1, 0
    while low < high:
        it += 1
        mid = (low + high) // 2
        if x <= A[mid]:
            high = mid
        else:
            low = mid + 1
    return low, it


def p_merge_aux(A: List, p1: int, r1: int, p2: int, r2: int, B: List, p3: int,
                on_step: Optional[Callable] = None, depth: int = 0) -> Cost:
    if p1 > r1 and p2 > r2:                                 # CLRS: both runs empty
        return 1, 1
    if r1 - p1 < r2 - p2:                                   # CLRS: make the first run the longer one
        p1, r1, p2, r2 = p2, r2, p1, r1
    q1 = (p1 + r1) // 2                                     # median of the longer run
    x = A[q1]
    q2, it = find_split_point(A, p2, r2, x)                 # where x splits the shorter run
    q3 = p3 + (q1 - p1) + (q2 - p2)                         # x's final slot in B
    B[q3] = x
    if on_step:
        on_step("place", (p1, r1, p2, r2, p3, q1, q2, q3, depth))
    own = 1 + it
    w1, s1 = p_merge_aux(A, p1, q1 - 1, p2, q2 - 1, B, p3, on_step, depth + 1)       # spawn
    w2, s2 = p_merge_aux(A, q1 + 1, r1, q2, r2, B, q3 + 1, on_step, depth + 1)       # call; then sync
    return own + w1 + w2, own + max(s1, s2)


def p_merge(A: List, p: int, q: int, r: int, on_step: Optional[Callable] = None) -> Cost:
    """CLRS P-MERGE: merge sorted A[p..q] and A[q+1..r] in place via a temporary B."""
    m = r - p + 1
    B = [None] * m
    if on_step:
        on_step("merge", (p, q, r))
    w, s = p_merge_aux(A, p, q, q + 1, r, B, 0, on_step)
    for i in range(m):                                      # CLRS: parallel for, copy B back into A
        A[p + i] = B[i]
    if on_step:
        on_step("copied", (p, q, r))
    return 1 + w + (2 * m - 1), 1 + s + ceil_lg(m) + 1


def p_merge_sort(A: List, p: int = 0, r: Optional[int] = None, on_step: Optional[Callable] = None) -> Cost:
    """CLRS P-MERGE-SORT: sort A[p..r] in place. Returns (work, span). on_step(event, info) is an optional hook:
    'merge' (p, q, r), 'place' (p1, r1, p2, r2, p3, q1, q2, q3, depth) and 'copied' (p, q, r)."""
    if r is None:
        r = len(A) - 1
    if p >= r:                                              # zero or one element
        return 1, 1
    q = (p + r) // 2
    w1, s1 = p_merge_sort(A, p, q, on_step)                 # spawn
    w2, s2 = p_merge_sort(A, q + 1, r, on_step)             # call; then sync
    wm, sm = p_merge(A, p, q, r, on_step)
    return 1 + w1 + w2 + wm, 1 + max(s1, s2) + sm


def lcg_keys(n: int, seed: int, mod: int = 1_000_000) -> List[int]:
    """Documented PRNG shared with Java: x = (6364136223846793005 x + 1442695040888963407) mod 2^64,
    key = (x >> 33) mod `mod`."""
    x, out = seed & MASK, []
    for _ in range(n):
        x = (6364136223846793005 * x + 1442695040888963407) & MASK
        out.append((x >> 33) % mod)
    return out


@dataclass(frozen=True)
class Event:
    ms: int
    event: str


def load(path: Path) -> List[Event]:
    with open(path, newline="") as f:
        return [Event(int(r["ms"]), r["event"]) for r in csv.DictReader(f)]


class Keyed:
    """Wrap a record so that comparisons use its timestamp."""
    __slots__ = ("k", "v")

    def __init__(self, k, v):
        self.k, self.v = k, v

    def __le__(self, o):
        return self.k <= o.k


def main(path: Optional[str] = None) -> None:
    events = load(Path(path) if path else Path(__file__).resolve().parents[1] / "data" / "gateway_events.csv")
    A = [Keyed(e.ms, e) for e in events]
    w, s = p_merge_sort(A)
    print("Time order:", ", ".join(f"{x.v.ms} {x.v.event}" for x in A))
    print(f"n = {len(A)}: work {w}, span {s}, parallelism {w / s:.2f}")
    for n in (1024, 16384):
        keys = lcg_keys(n, seed=2026)
        w, s = p_merge_sort(keys)
        assert keys == sorted(keys)
        print(f"n = {n}: work {w}, span {s}, parallelism {w / s:.1f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
