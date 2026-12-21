"""Doubly linked list with a sentinel (CLRS 4th ed., Section 10.2) applied to a
real problem: the recency list of a least-recently-used (LRU) cache of FX quotes
in a remittance app.

The sentinel L.nil sits between the tail and the head of a circular list:
L.nil.next is the first element and L.nil.prev the last, so LIST-PREPEND,
LIST-INSERT and LIST-DELETE never need special cases for an empty list or for
the ends. LIST-SEARCH is Theta(n); the other three are O(1).

LRU policy: on a hit, move the quote to the front; on a miss, fetch it upstream
and prepend it, first evicting the last element (L.nil.prev) if the cache is full.
(A production LRU also keeps a hash map from key to node so lookups are O(1);
here LIST-SEARCH does the lookup to show the list operations.)
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional


class Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev: "Node" = self
        self.next: "Node" = self


class DoublyLinkedList:
    """Circular, doubly linked list with sentinel nil (CLRS Figure 10.4)."""

    def __init__(self):
        self.nil = Node()                          # nil.next = head, nil.prev = tail
        self.size = 0
        self.probes = 0                            # nodes examined by LIST-SEARCH

    def list_search(self, k) -> Optional[Node]:   # CLRS LIST-SEARCH(L, k)
        x = self.nil.next
        while x is not self.nil and x.key != k:
            self.probes += 1
            x = x.next
        if x is self.nil:
            return None
        self.probes += 1                           # the node that matched
        return x

    def list_prepend(self, x: Node) -> None:      # CLRS LIST-PREPEND(L, x)
        x.next = self.nil.next
        self.nil.next.prev = x
        self.nil.next = x
        x.prev = self.nil
        self.size += 1

    def list_insert(self, x: Node, y: Node) -> None:   # CLRS LIST-INSERT(x, y): x after y
        x.next = y.next
        x.prev = y
        y.next.prev = x
        y.next = x
        self.size += 1

    def list_delete(self, x: Node) -> None:       # CLRS LIST-DELETE(L, x), with sentinel
        if x is self.nil:
            raise ValueError("cannot delete the sentinel")
        x.prev.next = x.next
        x.next.prev = x.prev
        x.prev = x.next = x                        # detach (tidier, not required)
        self.size -= 1

    def first(self) -> Optional[Node]:
        return None if self.nil.next is self.nil else self.nil.next

    def last(self) -> Optional[Node]:
        return None if self.nil.prev is self.nil else self.nil.prev

    def keys(self) -> List:
        out, x = [], self.nil.next
        while x is not self.nil:
            out.append(x.key)
            x = x.next
        return out

    def keys_backward(self) -> List:
        out, x = [], self.nil.prev
        while x is not self.nil:
            out.append(x.key)
            x = x.prev
        return out


@dataclass
class CacheReport:
    hits: int = 0
    misses: int = 0
    evicted: List[str] = field(default_factory=list)


class LRUCache:
    def __init__(self, capacity: int, on_step: Optional[Callable] = None):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity, self.L, self.on_step = capacity, DoublyLinkedList(), on_step
        self.report = CacheReport()

    def _emit(self, ev, key, node=None):
        if self.on_step:
            self.on_step(ev, key, node, self.L)

    def get(self, key, fetch: Callable):
        x = self.L.list_search(key)
        if x is not None:                          # hit: move to the front
            self.report.hits += 1
            self._emit("hit", key, x)
            if self.L.nil.next is not x:
                self.L.list_delete(x)
                self.L.list_prepend(x)
            self._emit("front", key, x)
            return x.value
        self.report.misses += 1                    # miss: fetch upstream
        self._emit("miss", key)
        if self.L.size == self.capacity:           # evict the least recently used
            old = self.L.nil.prev
            self._emit("evict", old.key, old)
            self.L.list_delete(old)
            self.report.evicted.append(old.key)
        x = Node(key, fetch(key))
        self.L.list_prepend(x)
        self._emit("insert", key, x)
        return x.value


CAPACITY = 4


def load(path: Path) -> List[Dict[str, str]]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def replay(rows: List[Dict[str, str]], capacity: int = CAPACITY, on_step: Optional[Callable] = None) -> LRUCache:
    cache = LRUCache(capacity, on_step)
    for r in rows:
        cache.get(r["pair"], lambda _k, r=r: float(r["upstream_rate"]))
    return cache


def main() -> None:
    rows = load(Path(__file__).resolve().parents[1] / "data" / "quote_requests.csv")
    c = replay(rows)
    rep = c.report
    print(f"Hits: {rep.hits}  Misses: {rep.misses}  Evictions: {len(rep.evicted)} ({', '.join(rep.evicted)})")
    print("Most to least recent:", ", ".join(c.L.keys()))
    print(f"Search probes: {c.L.probes}")


if __name__ == "__main__":
    main()
