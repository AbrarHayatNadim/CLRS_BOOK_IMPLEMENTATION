"""Bucket sort (CLRS 4th ed., Section 8.4) applied to a real problem: a lender's
credit-scoring model gives each applicant a probability of default in [0, 1).
The scores are spread roughly uniformly, and the risk team needs them ranked from
lowest to highest risk (e.g. to pick applicants for a pre-approved offer and to
flag scores of 0.80 or more for manual review).

BUCKET-SORT(A, n): make n empty buckets B[0..n-1]; put each A[i] into bucket
floor(n * A[i]); sort each bucket with insertion sort; concatenate the buckets
in order. Expected Θ(n) time when the inputs are uniform on [0, 1).
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, TypeVar

T = TypeVar("T")


@dataclass
class Stats:
    comparisons: int = 0
    nonempty_buckets: int = 0
    largest_bucket: int = 0


def insertion_sort(L: List[T], key: Callable[[T], float], stats: Stats) -> None:
    """CLRS: INSERTION-SORT, used on each bucket."""
    for i in range(1, len(L)):
        item, j = L[i], i - 1
        while j >= 0:
            stats.comparisons += 1
            if key(L[j]) <= key(item):
                break
            L[j + 1] = L[j]
            j -= 1
        L[j + 1] = item


def bucket_sort(A: List[T], key: Callable[[T], float] = lambda x: x, stats: Optional[Stats] = None,
                on_step: Optional[Callable] = None) -> List[T]:
    """CLRS: BUCKET-SORT(A, n). Keys must lie in [0, 1). Returns a new sorted list.
    on_step(event, index, bucket, B) is an optional hook for the animation."""
    stats = stats if stats is not None else Stats()
    n = len(A)
    B: List[List[T]] = [[] for _ in range(n)]       # CLRS: let B[0..n-1] be a new array of empty lists
    for i, x in enumerate(A):                        # CLRS: for i = 1 to n
        k = key(x)
        if not 0.0 <= k < 1.0:
            raise ValueError(f"key {k} outside [0, 1)")
        b = math.floor(n * k)                        # insert A[i] into list B[floor(n A[i])]
        B[b].append(x)
        if on_step:
            on_step("drop", i, b, B)
    for b in range(n):                               # CLRS: sort each list B[i] with insertion sort
        if B[b]:
            stats.nonempty_buckets += 1
            stats.largest_bucket = max(stats.largest_bucket, len(B[b]))
            before = list(B[b])
            insertion_sort(B[b], key, stats)
            if on_step and len(B[b]) > 1:
                on_step("sort", before, b, B)
    out = [x for bucket in B for x in bucket]        # concatenate B[0], B[1], ..., B[n-1]
    if on_step:
        on_step("concat", 0, 0, B)
    return out


@dataclass(frozen=True)
class Applicant:
    applicant_id: str
    score: float


def load(path: Path) -> List[Applicant]:
    with open(path, newline="") as f:
        return [Applicant(r["applicant"], float(r["risk_score"])) for r in csv.DictReader(f)]


REVIEW_THRESHOLD = 0.80


def main() -> None:
    apps = load(Path(__file__).resolve().parents[1] / "data" / "risk_scores.csv")
    s = Stats()
    ranked = bucket_sort(apps, key=lambda a: a.score, stats=s)
    print("Lowest to highest risk:", ", ".join(f"{a.applicant_id} {a.score:.2f}" for a in ranked))
    print("Manual review (score >= 0.80):", ", ".join(a.applicant_id for a in ranked if a.score >= REVIEW_THRESHOLD))
    print(f"Buckets used: {s.nonempty_buckets} of {len(apps)}  Largest bucket: {s.largest_bucket}  "
          f"Comparisons: {s.comparisons}")


if __name__ == "__main__":
    main()
