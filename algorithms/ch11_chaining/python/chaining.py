"""Hashing with chaining (CLRS 4th ed., Section 11.2) applied to a real problem:
a bank's customer directory that finds a customer record from an email address.

Each slot T[j] heads a doubly linked list of the elements whose keys hash to j.
CHAINED-HASH-INSERT(T, x): insert x at the head of list T[h(x.key)]      -- O(1) worst case
CHAINED-HASH-SEARCH(T, k): search list T[h(k)] for key k                  -- Theta(1 + alpha) expected
CHAINED-HASH-DELETE(T, x): unlink x from list T[h(x.key)]                -- O(1) given the element

Keys are strings, turned into integers explicitly (radix-128 digits, reduced mod the prime 2^31 - 1,
CLRS 11.3) and hashed with the division method h(k) = k mod m, so Python and Java agree bit for bit.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

P31 = 2_147_483_647          # the Mersenne prime 2^31 - 1


def string_key(s: str) -> int:
    """Interpret s as a radix-128 number, reduced mod 2^31 - 1 at every step (CLRS 11.3)."""
    k = 0
    for c in s.encode("ascii"):
        k = (k * 128 + c) % P31
    return k


@dataclass
class Stats:
    comparisons: int = 0       # key comparisons made while walking chains


class Node:
    """Doubly linked list element: key, satellite value, prev, next."""
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: str, value: object):
        self.key, self.value = key, value
        self.prev: Optional[Node] = None
        self.next: Optional[Node] = None


class ChainedHashTable:
    def __init__(self, m: int, stats: Optional[Stats] = None, on_step: Optional[Callable] = None):
        if m < 1:
            raise ValueError("m must be positive")
        self.m = m
        self.T: List[Optional[Node]] = [None] * m      # T[j] = head of chain j
        self.n = 0
        self.stats = stats or Stats()
        self.on_step = on_step

    def h(self, key: str) -> int:
        """Division method: h(k) = k mod m."""
        return string_key(key) % self.m

    def load_factor(self) -> float:
        return self.n / self.m

    def insert(self, key: str, value: object) -> Node:
        """CLRS: CHAINED-HASH-INSERT(T, x) -- put x at the head of T[h(x.key)]. Assumes key is absent."""
        j = self.h(key)
        x = Node(key, value)
        x.next = self.T[j]
        if self.T[j] is not None:
            self.T[j].prev = x
        self.T[j] = x
        self.n += 1
        if self.on_step:
            self.on_step("insert", j, x)
        return x

    def search(self, key: str) -> Optional[Node]:
        """CLRS: CHAINED-HASH-SEARCH(T, k) -- walk list T[h(k)]."""
        j = self.h(key)
        if self.on_step:
            self.on_step("hash", j, key)
        x = self.T[j]
        while x is not None:
            self.stats.comparisons += 1
            if self.on_step:
                self.on_step("visit", j, x)
            if x.key == key:
                if self.on_step:
                    self.on_step("found", j, x)
                return x
            x = x.next
        if self.on_step:
            self.on_step("miss", j, key)
        return None

    def delete_node(self, x: Node) -> None:
        """CLRS: CHAINED-HASH-DELETE(T, x) -- O(1) unlink from a doubly linked list."""
        j = self.h(x.key)
        if self.on_step:
            self.on_step("delete", j, x)
        if x.prev is not None:
            x.prev.next = x.next
        else:
            self.T[j] = x.next
        if x.next is not None:
            x.next.prev = x.prev
        x.prev = x.next = None
        self.n -= 1
        if self.on_step:
            self.on_step("deleted", j, x)

    # dictionary-style helpers built on the three CLRS procedures
    def put(self, key: str, value: object) -> None:
        x = self.search(key)
        if x is None:
            self.insert(key, value)
        else:
            x.value = value

    def delete(self, key: str) -> bool:
        x = self.search(key)
        if x is None:
            return False
        self.delete_node(x)
        return True

    def get(self, key: str) -> Optional[object]:
        x = self.search(key)
        return None if x is None else x.value

    def chain(self, j: int) -> List[Node]:
        out, x = [], self.T[j]
        while x is not None:
            out.append(x)
            x = x.next
        return out

    def items(self) -> List[Tuple[str, object]]:
        return [(x.key, x.value) for j in range(self.m) for x in self.chain(j)]


@dataclass
class Summary:
    added: int = 0
    hits: int = 0
    misses: int = 0
    deleted: int = 0
    delete_missing: int = 0


def load(path: Path) -> List[tuple]:
    with open(path, newline="") as f:
        return [(r["op"], r["email"], r["customer_id"]) for r in csv.DictReader(f)]


def run(ops: List[tuple], t: ChainedHashTable, on_op: Optional[Callable] = None) -> Summary:
    s = Summary()
    for op, email, cid in ops:
        if on_op:
            on_op(op, email, cid)
        if op == "add":                    # new customers: emails are unique (checked at sign-up)
            t.insert(email, cid)
            s.added += 1
        elif op == "find":
            if t.search(email) is None:
                s.misses += 1
            else:
                s.hits += 1
        elif op == "delete":
            if t.delete(email):
                s.deleted += 1
            else:
                s.delete_missing += 1
        else:
            raise ValueError(op)
    return s


def main() -> None:
    ops = load(Path(__file__).resolve().parents[1] / "data" / "customers.csv")
    st = Stats()
    t = ChainedHashTable(7, stats=st)
    s = run(ops, t)
    print("Chain lengths:", " ".join(str(len(t.chain(j))) for j in range(t.m)))
    print(f"Customers: {t.n}  Slots: {t.m}  Load factor: {t.load_factor():.2f}")
    print(f"Added: {s.added}  Find hits: {s.hits}  Find misses: {s.misses}  Deleted: {s.deleted}  "
          f"Delete-missing: {s.delete_missing}  Key comparisons: {st.comparisons}")


if __name__ == "__main__":
    main()
