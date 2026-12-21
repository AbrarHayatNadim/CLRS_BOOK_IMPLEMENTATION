"""Open addressing with double hashing (CLRS 4th ed., Section 11.4) applied to a real problem:
the symbol table of a compiler translating a small payroll script (rate, hours, gross, epf, socso, ...).

All entries live inside the table itself, no lists. Key k is tried at the probe sequence
    h(k, i) = (h1(k) + i * h2(k)) mod m,   i = 0, 1, ..., m - 1
with h1(k) = k mod m and h2(k) = 1 + (k mod m'), m = 13 prime and m' = 11 (as in the CLRS example),
so h2(k) is never 0 and is relatively prime to m: the sequence visits every slot.
HASH-INSERT takes the first empty slot; HASH-SEARCH stops at the key or at an empty (NIL) slot.
Deletion writes the special marker DELETED (a tombstone) so later searches keep probing past it.
Identifiers become integers explicitly (radix-128 digits mod 2^31 - 1, CLRS 11.3) so Python and Java agree.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

P31 = 2_147_483_647


def string_key(s: str) -> int:
    k = 0
    for c in s.encode("ascii"):
        k = (k * 128 + c) % P31
    return k


class _Deleted:
    def __repr__(self):
        return "DELETED"


DELETED = _Deleted()          # tombstone marker


class TableOverflow(Exception):
    """CLRS: 'error: hash table overflow'."""


@dataclass
class Stats:
    probes: int = 0


class OpenAddressTable:
    def __init__(self, m: int = 13, m2: int = 11, stats: Optional[Stats] = None, on_step: Optional[Callable] = None):
        if m < 1 or m2 < 1:
            raise ValueError("table sizes must be positive")
        self.m, self.m2 = m, m2
        self.T: List[object] = [None] * m          # None = NIL, DELETED, or (key, value)
        self.n = 0
        self.stats = stats or Stats()
        self.on_step = on_step

    def h1(self, key: str) -> int:
        return string_key(key) % self.m

    def h2(self, key: str) -> int:
        return 1 + string_key(key) % self.m2

    def probe(self, key: str, i: int) -> int:
        """Double hashing: h(k, i) = (h1(k) + i h2(k)) mod m."""
        return (self.h1(key) + i * self.h2(key)) % self.m

    def insert(self, key: str, value: object) -> int:
        """CLRS: HASH-INSERT(T, k). Assumes key is absent. Returns the slot used."""
        for i in range(self.m):
            q = self.probe(key, i)
            self.stats.probes += 1
            slot = self.T[q]
            free = slot is None or slot is DELETED
            if self.on_step:
                self.on_step("probe_insert", key, i, q, free)
            if free:
                self.T[q] = (key, value)
                self.n += 1
                return q
        raise TableOverflow("hash table overflow")

    def search(self, key: str) -> Optional[int]:
        """CLRS: HASH-SEARCH(T, k). Returns the slot holding key, or None."""
        for i in range(self.m):
            q = self.probe(key, i)
            self.stats.probes += 1
            slot = self.T[q]
            if slot is None:
                if self.on_step:
                    self.on_step("probe_search", key, i, q, "nil")
                return None
            hit = slot is not DELETED and slot[0] == key
            if self.on_step:
                self.on_step("probe_search", key, i, q, "hit" if hit else ("deleted" if slot is DELETED else "other"))
            if hit:
                return q
        return None                                # probed all m slots

    def delete(self, key: str) -> bool:
        """Search, then replace the entry by DELETED so probe sequences through this slot stay intact."""
        q = self.search(key)
        if q is None:
            return False
        self.T[q] = DELETED
        self.n -= 1
        if self.on_step:
            self.on_step("delete", key, -1, q, None)
        return True

    # dictionary-style helpers
    def put(self, key: str, value: object) -> int:
        q = self.search(key)
        if q is not None:
            self.T[q] = (key, value)
            return q
        return self.insert(key, value)

    def get(self, key: str) -> Optional[object]:
        q = self.search(key)
        return None if q is None else self.T[q][1]

    def load_factor(self) -> float:
        return self.n / self.m

    def items(self) -> List[Tuple[str, object]]:
        return [s for s in self.T if s is not None and s is not DELETED]


def load(path: Path) -> List[tuple]:
    with open(path, newline="") as f:
        return [(r["op"], r["name"], r["line"]) for r in csv.DictReader(f)]


def run(ops: List[tuple], t: OpenAddressTable, on_op: Optional[Callable] = None) -> List[str]:
    """Replay the compiler's symbol-table requests; return one short result per request."""
    out = []
    for op, name, line in ops:
        before = t.stats.probes
        if on_op:
            on_op(op, name)
        if op == "insert":
            q = t.insert(name, int(line))
            out.append(f"{name}@{q}")
        elif op == "search":
            q = t.search(name)
            out.append(f"{name}?{'miss' if q is None else q}")
        elif op == "delete":
            out.append(f"{name}-{'ok' if t.delete(name) else 'missing'}")
        else:
            raise ValueError(op)
        out[-1] += f"({t.stats.probes - before})"
    return out


def main() -> None:
    ops = load(Path(__file__).resolve().parents[1] / "data" / "symbols.csv")
    st = Stats()
    t = OpenAddressTable(13, 11, stats=st)
    results = run(ops, t)
    print("Requests:", " ".join(results))
    print("Table:", " ".join("." if s is None else ("D" if s is DELETED else s[0]) for s in t.T))
    print(f"Symbols: {t.n}  Slots: {t.m}  Load factor: {t.load_factor():.2f}  Total probes: {st.probes}")


if __name__ == "__main__":
    main()
