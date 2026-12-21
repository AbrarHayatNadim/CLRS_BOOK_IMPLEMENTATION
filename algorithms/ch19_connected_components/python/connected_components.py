"""Connected components with disjoint sets (CLRS 4th ed., Section 19.1) applied to fraud
detection: accounts that logged in from the same device are linked, and each connected group
of accounts is a candidate fraud ring.

CONNECTED-COMPONENTS(G): MAKE-SET(v) for every vertex; then for every edge (u, v), if
FIND-SET(u) != FIND-SET(v), UNION(u, v).
SAME-COMPONENT(u, v): return FIND-SET(u) == FIND-SET(v).
The sets are kept in a disjoint-set forest (union by rank + path compression, Section 19.3),
so the whole pass costs O((V + E) alpha(V)). It suits graphs whose edges arrive over time,
where re-running BFS or DFS after every new edge would be wasteful.
"""
from __future__ import annotations

import csv
from collections import OrderedDict
from pathlib import Path
from typing import Callable, Dict, Hashable, Iterable, List, Optional, Tuple


class DisjointSets:
    def __init__(self):
        self.p: Dict[Hashable, Hashable] = {}
        self.rank: Dict[Hashable, int] = {}

    def make_set(self, x):                      # CLRS: MAKE-SET(x)
        self.p[x] = x
        self.rank[x] = 0

    def find_set(self, x):                      # CLRS: FIND-SET(x), path compression
        root = x
        while self.p[root] != root:
            root = self.p[root]
        while self.p[x] != root:
            self.p[x], x = root, self.p[x]
        return root

    def union(self, x, y):                      # CLRS: UNION(x, y) = LINK(FIND-SET(x), FIND-SET(y))
        x, y = self.find_set(x), self.find_set(y)
        if x == y:
            return
        if self.rank[x] > self.rank[y]:         # CLRS: LINK, union by rank
            self.p[y] = x
        else:
            self.p[x] = y
            if self.rank[x] == self.rank[y]:
                self.rank[y] += 1


class Components:
    """Result of CONNECTED-COMPONENTS: answers SAME-COMPONENT queries."""

    def __init__(self, vertices: List[Hashable], ds: DisjointSets, unions: int):
        self.vertices, self.ds, self.unions = vertices, ds, unions

    # CLRS: SAME-COMPONENT(u, v)
    def same_component(self, u, v) -> bool:
        return self.ds.find_set(u) == self.ds.find_set(v)

    def groups(self) -> List[List[Hashable]]:
        g: "OrderedDict[Hashable, List]" = OrderedDict()
        for v in self.vertices:
            g.setdefault(self.ds.find_set(v), []).append(v)
        return sorted(g.values(), key=lambda c: (-len(c), self.vertices.index(c[0])))


# CLRS: CONNECTED-COMPONENTS(G)
def connected_components(vertices: Iterable[Hashable], edges: Iterable[Tuple], on_step: Optional[Callable] = None):
    vertices = list(vertices)
    ds = DisjointSets()
    for v in vertices:
        ds.make_set(v)
    if on_step:
        on_step("make_sets", {"ds": ds})
    unions = 0
    for e in edges:
        u, v = e[0], e[1]
        merged = ds.find_set(u) != ds.find_set(v)
        if merged:
            ds.union(u, v)
            unions += 1
        if on_step:
            on_step("edge", {"u": u, "v": v, "label": e[2] if len(e) > 2 else None, "merged": merged, "ds": ds})
    return Components(vertices, ds, unions)


def load(path: Path):
    """Accounts in order of first appearance, and edges (u, v, device) linking consecutive accounts
    seen on the same device."""
    accounts: List[str] = []
    by_device: "OrderedDict[str, List[str]]" = OrderedDict()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["account"] not in accounts:
                accounts.append(r["account"])
            by_device.setdefault(r["device"], []).append(r["account"])
    edges = [(accs[k], accs[k + 1], d) for d, accs in by_device.items() for k in range(len(accs) - 1)]
    return accounts, edges


RING_MIN = 3        # flag groups of at least this many accounts sharing devices


def main() -> None:
    accounts, edges = load(Path(__file__).resolve().parents[1] / "data" / "device_logins.csv")
    cc = connected_components(accounts, edges)
    groups = cc.groups()
    rings = [g for g in groups if len(g) >= RING_MIN]
    print(f"Accounts: {len(accounts)}  Shared-device links: {len(edges)}  Unions: {cc.unions}  "
          f"Components: {len(groups)}")
    print("Components:", "  ".join("{" + ", ".join(g) + "}" for g in groups))
    print(f"Suspected rings (>= {RING_MIN} accounts): {len(rings)}  "
          f"SAME-COMPONENT(A1, A3): {cc.same_component('A1', 'A3')}  "
          f"SAME-COMPONENT(A2, A8): {cc.same_component('A2', 'A8')}")


if __name__ == "__main__":
    main()
