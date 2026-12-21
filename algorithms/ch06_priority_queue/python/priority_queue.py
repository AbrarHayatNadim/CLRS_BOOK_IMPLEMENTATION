"""Max-priority queue on a binary max-heap (CLRS 4th ed., Section 6.5) applied to
a real problem: an emergency department's triage queue. Patients arrive with an
urgency score (higher = more urgent); the doctor always sees the most urgent
patient next, and a patient whose condition worsens has their score raised.

MAX-HEAP-MAXIMUM(A)          returns A[1]                         Θ(1)
MAX-HEAP-EXTRACT-MAX(A)      removes the root, MAX-HEAPIFY         O(lg n)
MAX-HEAP-INCREASE-KEY(A,x,k) raises a key, bubbles it up           O(lg n)
MAX-HEAP-INSERT(A, x, n)     adds with key -inf, then INCREASE-KEY O(lg n)
As in the 4th edition, each object keeps a handle (here a dict patient -> slot)
so INCREASE-KEY can find it in O(1). Indices are 0-based.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple


@dataclass
class Stats:
    comparisons: int = 0
    swaps: int = 0


def parent(i: int) -> int:     # CLRS: PARENT(i) = floor(i / 2)
    return (i - 1) // 2


@dataclass
class MaxPriorityQueue:
    """Binary max-heap of (key, item) pairs with a handle map item -> slot."""
    stats: Stats = field(default_factory=Stats)
    on_step: Optional[Callable] = None
    A: List[Tuple[float, str]] = field(default_factory=list)
    where: Dict[str, int] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.A)

    def _swap(self, i: int, j: int) -> None:
        self.A[i], self.A[j] = self.A[j], self.A[i]
        self.where[self.A[i][1]] = i
        self.where[self.A[j][1]] = j
        self.stats.swaps += 1
        if self.on_step:
            self.on_step("swap", i, j)

    def _max_heapify(self, i: int) -> None:
        """CLRS: MAX-HEAPIFY(A, i)."""
        n = len(self.A)
        l, r, largest = 2 * i + 1, 2 * i + 2, i
        if l < n:
            self.stats.comparisons += 1
            if self.A[l][0] > self.A[largest][0]:
                largest = l
        if r < n:
            self.stats.comparisons += 1
            if self.A[r][0] > self.A[largest][0]:
                largest = r
        if largest != i:
            self._swap(i, largest)
            self._max_heapify(largest)

    def maximum(self) -> Tuple[float, str]:
        """CLRS: MAX-HEAP-MAXIMUM(A)."""
        if not self.A:
            raise IndexError("heap underflow")
        return self.A[0]

    def extract_max(self) -> Tuple[float, str]:
        """CLRS: MAX-HEAP-EXTRACT-MAX(A)."""
        top = self.maximum()
        last = self.A.pop()                          # A[1] = A[n]; n = n - 1
        del self.where[top[1]]
        if self.A:
            self.A[0] = last
            self.where[last[1]] = 0
        if self.on_step:
            self.on_step("extract", top, last)
        if self.A:
            self._max_heapify(0)
        return top

    def increase_key(self, item: str, key: float) -> None:
        """CLRS: MAX-HEAP-INCREASE-KEY(A, x, k)."""
        i = self.where[item]
        if key < self.A[i][0]:
            raise ValueError("new key is smaller than current key")
        self.A[i] = (key, item)
        if self.on_step:
            self.on_step("increase", i, key)
        while i > 0:                                 # CLRS: while i > 1 and A[PARENT(i)].key < A[i].key
            self.stats.comparisons += 1
            if not self.A[parent(i)][0] < self.A[i][0]:
                break
            self._swap(i, parent(i))
            i = parent(i)
        if self.on_step:
            self.on_step("settled", i, key)

    def insert(self, item: str, key: float) -> None:
        """CLRS: MAX-HEAP-INSERT(A, x, n): add with key -inf, then increase it to key."""
        if item in self.where:
            raise ValueError(f"{item} already queued")
        self.A.append((float("-inf"), item))
        self.where[item] = len(self.A) - 1
        if self.on_step:
            self.on_step("insert", len(self.A) - 1, key)
        self.increase_key(item, key)

    def is_heap(self) -> bool:
        ok = all(self.A[parent(c)][0] >= self.A[c][0] for c in range(1, len(self.A)))
        return ok and all(self.A[i][1] == x for x, i in self.where.items())


@dataclass(frozen=True)
class Op:
    op: str
    patient: str
    priority: int
    complaint: str


def load(path: Path) -> List[Op]:
    with open(path, newline="") as f:
        return [Op(r["op"], r["patient"], int(r["priority"] or 0), r["complaint"]) for r in csv.DictReader(f)]


def run(ops: List[Op], on_step: Optional[Callable] = None, on_op: Optional[Callable] = None):
    """Replay the triage log. Returns (served list, queue)."""
    pq = MaxPriorityQueue(on_step=on_step)
    served = []
    for op in ops:
        if on_op:
            on_op("before", op, pq, served)
        if op.op == "INSERT":
            pq.insert(op.patient, op.priority)
        elif op.op == "INCREASE":
            pq.increase_key(op.patient, op.priority)
        elif op.op == "EXTRACT":
            served.append(pq.extract_max())
        else:
            raise ValueError(op.op)
        if on_op:
            on_op("after", op, pq, served)
    return served, pq


def main() -> None:
    ops = load(Path(__file__).resolve().parents[1] / "data" / "er_triage.csv")
    served, pq = run(ops)
    waiting = sorted(pq.A, key=lambda kv: (-kv[0], kv[1]))
    print("Served in order:", ", ".join(f"{p} ({k:.0f})" for k, p in served))
    print("Still waiting:", ", ".join(f"{p} ({k:.0f})" for k, p in waiting))
    print(f"Comparisons: {pq.stats.comparisons}  Swaps: {pq.stats.swaps}")


if __name__ == "__main__":
    main()
