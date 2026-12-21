"""Merge sort (CLRS 4th ed., Section 2.3) applied to a real problem:
putting a day's bank transactions, received out of order from several
branches, into time order for reconciliation.

The code follows the book's MERGE-SORT and MERGE procedures, with three
practical additions:
  * a key function, so any record type can be sorted;
  * stability: when two records have the same key, the one that arrived
    first stays first (CLRS's MERGE is stable because it takes from the
    left half on ties, line "if L[i] <= R[j]");
  * optional counting of comparisons and inversions (CLRS Problem 2-4),
    which measures how out of order the incoming feed was.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, TypeVar

T = TypeVar("T")


@dataclass
class Stats:
    comparisons: int = 0
    inversions: int = 0   # pairs (i, j), i < j, with key(A[i]) > key(A[j])


def merge(A: List[T], p: int, q: int, r: int, key: Callable[[T], object], stats: Optional[Stats] = None) -> None:
    """CLRS MERGE(A, p, q, r): merge sorted A[p..q] and A[q+1..r] (inclusive)."""
    L = A[p:q + 1]                 # left half, copied
    R = A[q + 1:r + 1]             # right half, copied
    i = j = 0
    k = p
    while i < len(L) and j < len(R):
        if stats:
            stats.comparisons += 1
        if key(L[i]) <= key(R[j]):  # "<=" keeps equal keys in arrival order (stable)
            A[k] = L[i]
            i += 1
        else:
            A[k] = R[j]
            j += 1
            if stats:               # R[j] jumps ahead of every element still in L
                stats.inversions += len(L) - i
        k += 1
    while i < len(L):              # copy what is left; no comparisons needed
        A[k] = L[i]; i += 1; k += 1
    while j < len(R):
        A[k] = R[j]; j += 1; k += 1


def merge_sort(A: List[T], p: int = 0, r: Optional[int] = None,
               key: Callable[[T], object] = lambda x: x, stats: Optional[Stats] = None) -> None:
    """CLRS MERGE-SORT(A, p, r): sorts A[p..r] in place (inclusive bounds)."""
    if r is None:
        r = len(A) - 1
    if p >= r:                     # zero or one element: already sorted
        return
    q = (p + r) // 2               # DIVIDE
    merge_sort(A, p, q, key, stats)        # CONQUER the left half
    merge_sort(A, q + 1, r, key, stats)    # CONQUER the right half
    merge(A, p, q, r, key, stats)          # COMBINE


def sorted_copy(items: Sequence[T], key: Callable[[T], object] = lambda x: x) -> tuple[List[T], Stats]:
    A = list(items)
    s = Stats()
    merge_sort(A, key=key, stats=s)
    return A, s


# ---------------------------------------------------------------- real-world use
@dataclass(frozen=True)
class Transaction:
    txn_id: str
    time: str        # "HH:MM", zero-padded, so string order = time order
    amount: float
    branch: str


def load_transactions(path: Path) -> List[Transaction]:
    with open(path, newline="") as f:
        return [Transaction(r["txn_id"], r["time"], float(r["amount"]), r["branch"]) for r in csv.DictReader(f)]


def main() -> None:
    data = Path(__file__).resolve().parents[1] / "data" / "transactions.csv"
    feed = load_transactions(data)
    ledger, s = sorted_copy(feed, key=lambda t: t.time)
    print("Arrival order :", " ".join(t.time for t in feed))
    print("Ledger order  :", " ".join(t.time for t in ledger))
    print(f"Comparisons   : {s.comparisons}")
    print(f"Inversions    : {s.inversions}  (pairs that arrived out of order)")
    for t in ledger:
        print(f"  {t.time}  {t.txn_id}  branch {t.branch}  ${t.amount:,.2f}")


if __name__ == "__main__":
    main()
