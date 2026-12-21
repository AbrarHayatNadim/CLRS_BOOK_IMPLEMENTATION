"""Linear probing with deletion (CLRS 4th ed., Section 11.5.1) applied to a real problem:
a payment gateway's in-memory cache of recent transaction IDs, used to reject duplicate submissions.
Entries expire and must be deleted, and the cache must stay fast and cache-friendly.

Linear probing: h(k, i) = (h1(k) + i) mod m, with h1(k) = k mod m. Keys that collide form runs
(clusters) of consecutive occupied slots; a search stops at the first empty slot.
LINEAR-PROBING-HASH-DELETE(T, q) deletes without DELETED markers: it empties slot q, then scans
forward q' = q+1, q+2, ... and moves the key k' at q' back into the hole whenever the hole lies on
k''s probe path before q', i.e. when g(k', q) < g(k', q') with g(k, q) = (q - h1(k)) mod m.
The scan stops at the first empty slot, so every remaining key is still reachable.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple


class TableOverflow(Exception):
    """CLRS: 'error: hash table overflow'."""


@dataclass
class Stats:
    probes: int = 0      # slots examined by insert and search
    moves: int = 0       # keys moved back by deletions


class LinearProbingTable:
    def __init__(self, m: int, stats: Optional[Stats] = None, on_step: Optional[Callable] = None):
        if m < 1:
            raise ValueError("m must be positive")
        self.m = m
        self.T: List[Optional[Tuple[int, object]]] = [None] * m
        self.n = 0
        self.stats = stats or Stats()
        self.on_step = on_step

    def h1(self, k: int) -> int:
        return k % self.m

    def g(self, k: int, q: int) -> int:
        """Probe number at which key k reaches slot q: g(k, q) = (q - h1(k)) mod m."""
        return (q - self.h1(k)) % self.m

    def insert(self, k: int, value: object) -> int:
        """CLRS: HASH-INSERT with h(k, i) = (h1(k) + i) mod m. Assumes k is absent."""
        for i in range(self.m):
            q = (self.h1(k) + i) % self.m
            self.stats.probes += 1
            free = self.T[q] is None
            if self.on_step:
                self.on_step("probe_insert", k, i, q, free)
            if free:
                self.T[q] = (k, value)
                self.n += 1
                return q
        raise TableOverflow("hash table overflow")

    def search(self, k: int) -> Optional[int]:
        """CLRS: HASH-SEARCH with linear probing. Returns the slot or None."""
        for i in range(self.m):
            q = (self.h1(k) + i) % self.m
            self.stats.probes += 1
            slot = self.T[q]
            res = "nil" if slot is None else ("hit" if slot[0] == k else "other")
            if self.on_step:
                self.on_step("probe_search", k, i, q, res)
            if res == "nil":
                return None
            if res == "hit":
                return q
        return None

    def delete_slot(self, q: int) -> None:
        """CLRS: LINEAR-PROBING-HASH-DELETE(T, q)."""
        while True:
            self.T[q] = None                             # make slot q empty
            if self.on_step:
                self.on_step("hole", None, 0, q, None)
            qq = q                                       # starting point for the scan
            while True:                                  # repeat ... until g(k', q) < g(k', q')
                qq = (qq + 1) % self.m
                if self.T[qq] is None:
                    if self.on_step:
                        self.on_step("stop", None, 0, qq, q)
                    return                               # an empty slot ends the run: done
                kk = self.T[qq][0]
                move = self.g(kk, q) < self.g(kk, qq)    # was hole q probed before q' for key k'?
                if self.on_step:
                    self.on_step("scan", kk, qq, q, move)
                if move:
                    break
            self.T[q] = self.T[qq]                       # move k' into slot q
            self.stats.moves += 1
            if self.on_step:
                self.on_step("move", kk, qq, q, None)
            q = qq                                       # now free up slot q'

    def delete(self, k: int) -> bool:
        q = self.search(k)
        if q is None:
            return False
        self.n -= 1
        self.delete_slot(q)
        return True

    # dictionary-style helpers
    def put(self, k: int, value: object) -> int:
        q = self.search(k)
        if q is not None:
            self.T[q] = (k, value)
            return q
        return self.insert(k, value)

    def get(self, k: int) -> Optional[object]:
        q = self.search(k)
        return None if q is None else self.T[q][1]

    def load_factor(self) -> float:
        return self.n / self.m

    def items(self) -> List[Tuple[int, object]]:
        return [s for s in self.T if s is not None]


def load(path: Path) -> List[tuple]:
    with open(path, newline="") as f:
        return [(r["op"], int(r["txn_id"]), r["status"]) for r in csv.DictReader(f)]


def run(ops: List[tuple], t: LinearProbingTable, on_op: Optional[Callable] = None) -> List[str]:
    out = []
    for op, k, status in ops:
        p0 = t.stats.probes
        if on_op:
            on_op(op, k)
        if op == "insert":
            out.append(f"+{k}@{t.insert(k, status)}")
        elif op == "search":
            q = t.search(k)
            out.append(f"?{k}:{'miss' if q is None else q}")
        elif op == "delete":
            out.append(f"-{k}:{'ok' if t.delete(k) else 'missing'}")
        else:
            raise ValueError(op)
        out[-1] += f"({t.stats.probes - p0})"
    return out


def main() -> None:
    ops = load(Path(__file__).resolve().parents[1] / "data" / "payments.csv")
    st = Stats()
    t = LinearProbingTable(11, stats=st)
    res = run(ops, t)
    print("Requests:", " ".join(res))
    print("Table:", " ".join("." if s is None else str(s[0]) for s in t.T))
    print(f"Cached: {t.n}  Slots: {t.m}  Load factor: {t.load_factor():.2f}  Probes: {st.probes}  Keys moved by deletes: {st.moves}")


if __name__ == "__main__":
    main()
