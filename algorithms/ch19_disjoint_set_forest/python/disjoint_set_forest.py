"""Disjoint-set forest (CLRS 4th ed., Section 19.3) applied to entity resolution: a bank merges
customer records from its branch, app, card and insurance systems whenever two records share an
email address or phone number. Each group of linked records is one real customer.

MAKE-SET(x): x.p = x, x.rank = 0.
UNION(x, y) = LINK(FIND-SET(x), FIND-SET(y)).
LINK(x, y): union by rank: the root of smaller rank points to the other; on a tie y becomes the
            root and its rank grows by 1.
FIND-SET(x): path compression: every node on the path from x to the root is made to point
            straight at the root. (CLRS writes it recursively; this two-pass loop does the same.)
With both heuristics, m operations on n elements take O(m alpha(n)) time (Theorem 19.14).
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Callable, Dict, Hashable, List, Optional


class DisjointSetForest:
    def __init__(self, on_step: Optional[Callable] = None):
        self.p: Dict[Hashable, Hashable] = {}
        self.rank: Dict[Hashable, int] = {}
        self.links = 0
        self.compressed = 0           # parent pointers changed by path compression
        self.on_step = on_step        # on_step(event, info)

    def _emit(self, event, **info):
        if self.on_step:
            self.on_step(event, info)

    # CLRS: MAKE-SET(x)
    def make_set(self, x) -> None:
        if x in self.p:
            raise ValueError(f"{x} already in a set")
        self.p[x] = x
        self.rank[x] = 0
        self._emit("make_set", x=x)

    # CLRS: FIND-SET(x) with path compression
    def find_set(self, x):
        path = [x]
        while self.p[path[-1]] != path[-1]:          # pass 1: walk up to the root
            path.append(self.p[path[-1]])
        root = path[-1]
        self._emit("find", x=x, path=path, root=root)
        changed = []
        for y in path[:-1]:                            # pass 2: point every node at the root
            if self.p[y] != root:
                self.p[y] = root
                changed.append(y)
        if changed:
            self.compressed += len(changed)
            self._emit("compress", nodes=changed, root=root)
        return root

    # CLRS: LINK(x, y) for roots x and y (union by rank)
    def link(self, x, y) -> None:
        if x == y:
            return
        self.links += 1
        if self.rank[x] > self.rank[y]:
            self.p[y] = x
            self._emit("link", child=y, parent=x, grew=False)
        else:
            self.p[x] = y
            grew = self.rank[x] == self.rank[y]
            if grew:
                self.rank[y] += 1
            self._emit("link", child=x, parent=y, grew=grew)

    # CLRS: UNION(x, y)
    def union(self, x, y) -> bool:
        """Merge the sets of x and y; returns False if they were already together."""
        rx, ry = self.find_set(x), self.find_set(y)
        if rx == ry:
            self._emit("same", x=x, y=y, root=rx)
            return False
        self.link(rx, ry)
        return True

    def groups(self) -> List[List[Hashable]]:
        g = defaultdict(list)
        for x in self.p:
            g[self.find_set(x)].append(x)
        return sorted(g.values(), key=lambda v: (-len(v), str(v[0])))


def load(path: Path):
    with open(path, newline="") as f:
        return [(r["record"], r["source"], r["email"], r["phone"]) for r in csv.DictReader(f)]


def resolve(records, on_step=None, ds: Optional[DisjointSetForest] = None):
    """MAKE-SET every record, then UNION each record with the first earlier record that shares
    its email or its phone. Returns (forest, list of (record, earlier record, shared field)).
    An empty forest may be passed in (the animation does this to watch its state)."""
    if ds is None:
        ds = DisjointSetForest(on_step)
    for rec, *_ in records:
        ds.make_set(rec)
    first: Dict[tuple, str] = {}
    unions = []
    for rec, _, email, phone in records:
        for field, value in (("email", email), ("phone", phone)):
            key = (field, value)
            if key in first:
                unions.append((rec, first[key], field))
                if ds.on_step:
                    ds.on_step("union", {"x": rec, "y": first[key], "field": field, "value": value})
                ds.union(rec, first[key])
            else:
                first[key] = rec
    return ds, unions


def main() -> None:
    records = load(Path(__file__).resolve().parents[1] / "data" / "customer_records.csv")
    ds, unions = resolve(records)
    links, compressed, max_rank = ds.links, ds.compressed, max(ds.rank.values())
    groups = ds.groups()
    print(f"Records: {len(records)}  Shared-contact links: {len(unions)}  Distinct customers: {len(groups)}")
    print("Customers:", "  ".join("{" + ", ".join(g) + "}" for g in groups))
    print(f"Links: {links}  Pointers compressed: {compressed}  Max rank: {max_rank}")


if __name__ == "__main__":
    main()
