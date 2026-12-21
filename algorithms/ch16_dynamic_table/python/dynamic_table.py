"""Dynamic tables (CLRS 4th ed., Section 16.4) applied to a bank's in-memory buffer of pending
instant transfers: transfers arrive in the morning (TABLE-INSERT) and are settled and removed
later (TABLE-DELETE). The buffer is an array that doubles when full and halves when the load
factor alpha = num/size falls below 1/4, so memory always stays within 4x of what is used.

Cost model (as in CLRS): 1 per elementary insertion or deletion, plus 1 per item copied when the
table is reallocated. Potential function (16.4.2):
    Phi(T) = 2 * num - size      if alpha >= 1/2
    Phi(T) = size / 2 - num      if alpha <  1/2
Amortized cost = actual + delta Phi: at most 3 for TABLE-INSERT and at most 2 for TABLE-DELETE.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable, List, Optional


@dataclass
class Record:
    op: str
    item: object
    actual: int            # 1 + items copied
    amortized: Fraction    # actual + Phi_after - Phi_before
    size: int
    num: int
    resized: bool


class DynamicTable:
    def __init__(self, on_step: Optional[Callable] = None):
        self.table: List[object] = []     # the allocated array; len(table) == size
        self.num = 0
        self.history: List[Record] = []
        self.on_step = on_step            # on_step(event, info): "resize", "done"

    @property
    def size(self) -> int:
        return len(self.table)

    def load_factor(self) -> Fraction:
        return Fraction(self.num, self.size) if self.size else Fraction(1)   # CLRS: empty table has alpha = 1

    def potential(self) -> Fraction:
        if 2 * self.num >= self.size:
            return Fraction(2 * self.num - self.size)
        return Fraction(self.size, 2) - self.num

    def _reallocate(self, new_size: int) -> int:
        """Allocate a new array and copy the num items into it; returns the copy cost."""
        if self.on_step:
            self.on_step("resize", {"old": self.size, "new": new_size})
        new = [None] * new_size
        for i in range(self.num):
            new[i] = self.table[i]
        self.table = new
        return self.num

    def _log(self, op, item, actual, phi_before, resized):
        rec = Record(op, item, actual, actual + self.potential() - phi_before, self.size, self.num, resized)
        self.history.append(rec)
        if self.on_step:
            self.on_step("done", rec)
        return rec

    # CLRS: TABLE-INSERT(T, x)
    def insert(self, x) -> Record:
        phi, copies, resized = self.potential(), 0, False
        if self.size == 0:                       # allocate a 1-slot table
            self.table = [None]
            if self.on_step:
                self.on_step("resize", {"old": 0, "new": 1})
            resized = True
        elif self.num == self.size:              # full: expand to twice the size
            copies = self._reallocate(2 * self.size)
            resized = True
        self.table[self.num] = x                 # elementary insertion
        self.num += 1
        return self._log("insert", x, 1 + copies, phi, resized)

    # CLRS: TABLE-DELETE(T, x)
    def delete(self, x) -> Record:
        phi = self.potential()
        try:
            i = self.table.index(x, 0, self.num)
        except ValueError:
            raise KeyError(x) from None
        self.table[i] = self.table[self.num - 1]   # elementary deletion: the last item fills the hole
        self.table[self.num - 1] = None
        self.num -= 1
        copies, resized = 0, False
        if 4 * self.num < self.size:             # alpha < 1/4: contract to half the size
            copies = self._reallocate(self.size // 2)
            resized = True
        return self._log("delete", x, 1 + copies, phi, resized)

    def items(self) -> List[object]:
        return self.table[:self.num]

    def total_actual(self) -> int:
        return sum(r.actual for r in self.history)

    def total_amortized(self) -> Fraction:
        return sum((r.amortized for r in self.history), Fraction(0))


def load(path: Path):
    with open(path, newline="") as f:
        return [(r["op"], r["id"], int(r["amount_rm"]) if r["amount_rm"] else None) for r in csv.DictReader(f)]


def run(ops, on_step=None) -> DynamicTable:
    t = DynamicTable(on_step)
    for op, tid, _ in ops:
        t.insert(tid) if op == "insert" else t.delete(tid)
    return t


def main() -> None:
    ops = load(Path(__file__).resolve().parents[1] / "data" / "transfers.csv")
    t = run(ops)
    ins = sum(op == "insert" for op, _, _ in ops)
    dels = len(ops) - ins
    sizes = [r.size for r in t.history]
    print(f"Operations: {len(ops)} ({ins} inserts, {dels} deletes)  Actual cost: {t.total_actual()}  "
          f"Bound 3*inserts + 2*deletes: {3 * ins + 2 * dels}")
    exp = sum(r.resized and r.op == "insert" and r.size > 1 for r in t.history)
    con = sum(r.resized and r.op == "delete" for r in t.history)
    print(f"Expansions: {exp}  Contractions: {con}  Peak size: {max(sizes)}  "
          f"Final size: {t.size} holding {t.num} ({', '.join(t.items())})")


if __name__ == "__main__":
    main()
