"""B-tree (CLRS 4th ed., Chapter 18) applied to a core-banking index: accounts are indexed by
account number in a B-tree whose nodes are disk pages, so a lookup reads only O(log_t n) pages.

Procedures (CLRS names): B-TREE-CREATE, B-TREE-SEARCH, B-TREE-SPLIT-CHILD, B-TREE-INSERT
(with B-TREE-SPLIT-ROOT when the root is full) and B-TREE-INSERT-NONFULL. Insertion is
single-pass: every full node met on the way down is split *before* descending into it, so a
parent always has room for the median key pushed up.

Minimum degree t >= 2: every node except the root holds t-1 .. 2t-1 keys; all leaves have
the same depth. Keys are 0-based here (CLRS x.key_1..x.key_n are keys[0..n-1]).
DISK-READ / DISK-WRITE are counted, not performed.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple


@dataclass(eq=False)
class Node:
    leaf: bool = True
    keys: List[int] = field(default_factory=list)
    c: List["Node"] = field(default_factory=list)     # children; len(c) == len(keys) + 1 when internal

    @property
    def n(self) -> int:
        return len(self.keys)


@dataclass
class Stats:
    disk_reads: int = 0
    disk_writes: int = 0
    splits: int = 0


class BTree:
    # CLRS: B-TREE-CREATE(T)
    def __init__(self, t: int = 2, on_step: Optional[Callable] = None):
        if t < 2:
            raise ValueError("minimum degree t must be >= 2")
        self.t = t
        self.stats = Stats()
        self.on_step = on_step            # on_step(event, info) for the animation
        self.root = Node(leaf=True)
        self.last_visits = 0
        self._disk_write(self.root)

    def _disk_read(self, x: Node):
        self.stats.disk_reads += 1

    def _disk_write(self, x: Node):
        self.stats.disk_writes += 1

    def _emit(self, event, **info):
        if self.on_step:
            self.on_step(event, info)

    # CLRS: B-TREE-SEARCH(x, k); returns (node, index) or None
    def search(self, k: int, x: Optional[Node] = None) -> Optional[Tuple[Node, int]]:
        x = x or self.root
        self.last_visits = 0
        while True:
            self.last_visits += 1                  # nodes (disk pages) examined
            i = 0
            while i < x.n and k > x.keys[i]:
                i += 1
            self._emit("search_visit", x=x, k=k, i=i)
            if i < x.n and k == x.keys[i]:
                self._emit("found", x=x, k=k, i=i)
                return x, i
            if x.leaf:
                self._emit("not_found", x=x, k=k)
                return None
            x = x.c[i]
            self._disk_read(x)                     # DISK-READ(x.c_i)

    # CLRS: B-TREE-SPLIT-CHILD(x, i): x.c[i] is full; its median moves up into x
    def split_child(self, x: Node, i: int) -> None:
        t = self.t
        y = x.c[i]
        z = Node(leaf=y.leaf)
        median = y.keys[t - 1]
        z.keys = y.keys[t:]                        # the largest t-1 keys go to the new node z
        if not y.leaf:
            z.c = y.c[t:]                          # with their t children
            y.c = y.c[:t]
        y.keys = y.keys[:t - 1]                    # y keeps the smallest t-1 keys
        x.c.insert(i + 1, z)
        x.keys.insert(i, median)
        self.stats.splits += 1
        for node in (y, z, x):
            self._disk_write(node)
        self._emit("split", x=x, i=i, y=y, z=z, median=median)

    # CLRS: B-TREE-INSERT(T, k)
    def insert(self, k: int) -> None:
        r = self.root
        self._emit("insert", k=k)
        if r.n == 2 * self.t - 1:
            s = self._split_root()
            self._insert_nonfull(s, k)
        else:
            self._insert_nonfull(r, k)

    # CLRS: B-TREE-SPLIT-ROOT(T): the only way a B-tree grows taller
    def _split_root(self) -> Node:
        s = Node(leaf=False, c=[self.root])
        self.root = s
        self._emit("new_root", s=s)
        self.split_child(s, 0)
        return s

    # CLRS: B-TREE-INSERT-NONFULL(x, k)
    def _insert_nonfull(self, x: Node, k: int) -> None:
        while True:
            i = x.n - 1
            if x.leaf:
                while i >= 0 and k < x.keys[i]:   # shift larger keys right
                    i -= 1
                x.keys.insert(i + 1, k)
                self._disk_write(x)
                self._emit("leaf_insert", x=x, k=k)
                return
            while i >= 0 and k < x.keys[i]:
                i -= 1
            i += 1
            self._disk_read(x.c[i])                # DISK-READ(x.c_i)
            self._emit("descend", x=x, i=i, k=k)
            if x.c[i].n == 2 * self.t - 1:         # full child: split before going down
                self.split_child(x, i)
                if k > x.keys[i]:
                    i += 1
            x = x.c[i]

    # ------------------------------------------------------------ helpers
    def inorder(self, x: Optional[Node] = None) -> List[int]:
        x = x or self.root
        if x.leaf:
            return list(x.keys)
        out = []
        for i in range(x.n):
            out += self.inorder(x.c[i])
            out.append(x.keys[i])
        return out + self.inorder(x.c[x.n])

    def height(self) -> int:
        h, x = 0, self.root
        while not x.leaf:
            x, h = x.c[0], h + 1
        return h

    def nodes_by_level(self) -> List[List[Node]]:
        levels, cur = [], [self.root]
        while cur:
            levels.append(cur)
            cur = [c for x in cur for c in x.c]
        return levels

    def __len__(self) -> int:
        return sum(x.n for lvl in self.nodes_by_level() for x in lvl)


def load(path: Path):
    """Rows (op, account, branch) with op in {insert, search}."""
    with open(path, newline="") as f:
        return [(r["op"], int(r["account"]), r["branch"]) for r in csv.DictReader(f)]


T = 2


def main() -> None:
    rows = load(Path(__file__).resolve().parents[1] / "data" / "accounts.csv")
    tree = BTree(T)
    for op, acc, _ in rows:
        if op == "insert":
            tree.insert(acc)
    st = tree.stats
    print(f"Inserted: {len(tree)}  t = {T}  Height: {tree.height()}  Nodes: "
          f"{sum(len(l) for l in tree.nodes_by_level())}  Splits: {st.splits}  "
          f"Disk reads: {st.disk_reads}  Disk writes: {st.disk_writes}")
    print("Root:", tree.root.keys)
    for op, acc, _ in rows:
        if op == "search":
            hit = tree.search(acc)
            print(f"Search {acc}: {'found' if hit else 'not found'}, {tree.last_visits} nodes visited")


if __name__ == "__main__":
    main()
