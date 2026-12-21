"""Direct-address table (CLRS 4th ed., Section 11.1) applied to a real problem:
seat bookings on a 12-seat express bus (Kuala Lumpur -> Penang), looked up by seat number.

When the universe of keys U is small, keep an array T with one slot per possible key:
DIRECT-ADDRESS-SEARCH(T, k) returns T[k], DIRECT-ADDRESS-INSERT(T, x) sets T[x.key] = x and
DIRECT-ADDRESS-DELETE(T, x) sets T[x.key] = NIL. Each is Theta(1) worst case.
Seat numbers run 1..12, so key k lives in slot k - lo (0-based array; CLRS uses U = {0, ..., m-1}).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional


@dataclass
class Stats:
    accesses: int = 0          # slot reads + writes: exactly one per operation


@dataclass(frozen=True)
class Booking:
    seat: int                  # the key
    ref: str                   # satellite data


class DirectAddressTable:
    """Keys are integers lo..hi. Slot k - lo holds the element with key k, or None (NIL)."""

    def __init__(self, lo: int, hi: int, stats: Optional[Stats] = None, on_step: Optional[Callable] = None):
        if hi < lo:
            raise ValueError("empty universe")
        self.lo, self.hi = lo, hi
        self.T: List[Optional[Booking]] = [None] * (hi - lo + 1)
        self.stats = stats or Stats()
        self.on_step = on_step

    def _slot(self, k: int) -> int:
        if not self.lo <= k <= self.hi:
            raise KeyError(f"key {k} outside universe {self.lo}..{self.hi}")
        return k - self.lo

    def search(self, k: int) -> Optional[Booking]:
        """CLRS: DIRECT-ADDRESS-SEARCH(T, k) -- return T[k]."""
        q = self._slot(k)
        self.stats.accesses += 1
        if self.on_step:
            self.on_step("search", k, q)
        return self.T[q]

    def insert(self, x: Booking) -> None:
        """CLRS: DIRECT-ADDRESS-INSERT(T, x) -- T[x.key] = x (overwrites, as in the book)."""
        q = self._slot(x.seat)
        self.T[q] = x
        self.stats.accesses += 1
        if self.on_step:
            self.on_step("insert", x.seat, q)

    def delete(self, k: int) -> None:
        """CLRS: DIRECT-ADDRESS-DELETE(T, x) -- T[x.key] = NIL. Deleting an empty slot is a no-op."""
        q = self._slot(k)
        self.T[q] = None
        self.stats.accesses += 1
        if self.on_step:
            self.on_step("delete", k, q)

    def items(self) -> List[Booking]:
        return [x for x in self.T if x is not None]


@dataclass
class Summary:
    booked: int = 0
    rejected: int = 0
    cancelled: int = 0
    cancel_empty: int = 0
    hits: int = 0
    misses: int = 0


def load(path: Path) -> List[tuple]:
    with open(path, newline="") as f:
        return [(r["op"], int(r["seat"]), r["ref"]) for r in csv.DictReader(f)]


def run(ops: List[tuple], table: DirectAddressTable, on_op: Optional[Callable] = None) -> Summary:
    """Replay booking requests: book (reject if taken), cancel, find."""
    s = Summary()
    for op, seat, ref in ops:
        if on_op:
            on_op(op, seat, ref)
        if op == "book":
            if table.search(seat) is not None:
                s.rejected += 1
            else:
                table.insert(Booking(seat, ref))
                s.booked += 1
        elif op == "cancel":
            if table.search(seat) is None:
                s.cancel_empty += 1
            else:
                table.delete(seat)
                s.cancelled += 1
        elif op == "find":
            if table.search(seat) is None:
                s.misses += 1
            else:
                s.hits += 1
        else:
            raise ValueError(op)
    return s


def main() -> None:
    ops = load(Path(__file__).resolve().parents[1] / "data" / "bookings.csv")
    t = DirectAddressTable(1, 12)
    s = run(ops, t)
    print("Occupied seats:", ", ".join(f"{b.seat}={b.ref}" for b in t.items()))
    print(f"Booked: {s.booked}  Rejected: {s.rejected}  Cancelled: {s.cancelled}  Cancel-empty: {s.cancel_empty}  "
          f"Find hits: {s.hits}  Find misses: {s.misses}")
    print(f"Operations: {len(ops)}  Slot accesses: {t.stats.accesses}")


if __name__ == "__main__":
    main()
