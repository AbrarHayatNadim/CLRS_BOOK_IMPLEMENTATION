"""Counting sort (CLRS 4th ed., Section 8.2) applied to a real problem: a bank's
credit team works through loan applications best risk grade first (grade 0 =
lowest risk, 5 = highest), and applications with the same grade must keep their
arrival order (first come, first served). Grades are small integers, so counting
sort orders them in Θ(n + k) time without comparing keys, and it is stable.

COUNTING-SORT(A, n, k):
  1. C[i] = number of items with key i            (count)
  2. C[i] = number of items with key <= i         (running sum)
  3. for j = n downto 1: B[C[A[j]]] = A[j]; C[A[j]] -= 1   (place, back to front)
Going back to front in step 3 is what makes the sort stable.
"""
from __future__ import annotations

import csv
from itertools import accumulate
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, TypeVar

T = TypeVar("T")


def counting_sort(A: List[T], k: int, key: Callable[[T], int] = lambda x: x,
                  on_step: Optional[Callable] = None) -> List[T]:
    """Return a new list B with A's items in ascending key order; keys must be in 0..k.
    on_step(event, index, value, C) is an optional hook for the animation."""
    n = len(A)
    B: List[Optional[T]] = [None] * n
    C = [0] * (k + 1)                                # CLRS: let C[0..k] be a new array, all 0
    for j in range(n):                               # CLRS: for j = 1 to n
        kj = key(A[j])
        if not 0 <= kj <= k:
            raise ValueError(f"key {kj} outside 0..{k}")
        C[kj] += 1                                   # C[i] now holds the number of keys equal to i
        if on_step:
            on_step("count", j, kj, C)
    for i in range(1, k + 1):                        # CLRS: for i = 1 to k
        C[i] += C[i - 1]                             # C[i] now holds the number of keys <= i
        if on_step:
            on_step("prefix", i, C[i], C)
    for j in range(n - 1, -1, -1):                   # CLRS: for j = n downto 1 (keeps it stable)
        kj = key(A[j])
        B[C[kj] - 1] = A[j]                          # 1-based B[C[A[j]]] is 0-based B[C[A[j]] - 1]
        C[kj] -= 1                                   # the next equal key goes one slot to the left
        if on_step:
            on_step("place", j, C[kj], C)
    return B  # type: ignore[return-value]


@dataclass(frozen=True)
class Application:
    app_id: str
    grade: int


def load(path: Path) -> List[Application]:
    with open(path, newline="") as f:
        return [Application(r["application"], int(r["risk_grade"])) for r in csv.DictReader(f)]


MAX_GRADE = 5


def main() -> None:
    apps = load(Path(__file__).resolve().parents[1] / "data" / "loan_queue.csv")
    counts = [0] * (MAX_GRADE + 1)
    for a in apps:
        counts[a.grade] += 1
    out = counting_sort(apps, MAX_GRADE, key=lambda a: a.grade)
    print("Applications per grade:", counts)
    print("Running totals (last position of each grade):", list(accumulate(counts)))
    print("Work order:", ", ".join(f"{a.app_id}({a.grade})" for a in out))


if __name__ == "__main__":
    main()
