"""Binary search tree (CLRS 4th ed., Chapter 12, Sections 12.2-12.3) applied to a real problem:
an FX desk's rate board keyed by ISO 4217 currency code.

The desk adds currencies as it starts quoting them, looks codes up (TREE-SEARCH),
asks for the alphabetically first / next code (TREE-MINIMUM, TREE-SUCCESSOR) to page
through the board, and removes codes it stops quoting (TRANSPLANT, TREE-DELETE).
Every operation costs O(h), where h is the height of the tree.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterator, List, Optional


@dataclass(eq=False)
class Node:
    key: object
    value: object = None
    left: Optional["Node"] = None
    right: Optional["Node"] = None
    p: Optional["Node"] = None


@dataclass
class Stats:
    comparisons: int = 0


class BST:
    """CLRS binary search tree. on_step(event, node, other) is an optional observer hook:
    events: 'compare' (search/insert visits node), 'insert' (node attached under other),
    'min' (walking left at node), 'up' (successor climbs to node), 'transplant' (node replaced by other),
    'link' (node gets child other), 'delete' (node removed)."""

    def __init__(self, on_step: Optional[Callable] = None):
        self.root: Optional[Node] = None
        self.on_step = on_step
        self.stats = Stats()

    def _ev(self, event, node=None, other=None):
        if self.on_step:
            self.on_step(event, node, other)

    # CLRS: ITERATIVE-TREE-SEARCH(x, k)
    def search(self, k, x: Optional[Node] = None) -> Optional[Node]:
        x = self.root if x is None else x
        while x is not None:
            self.stats.comparisons += 1
            self._ev("compare", x)
            if k == x.key:
                return x
            x = x.left if k < x.key else x.right
        return None

    # CLRS: TREE-MINIMUM(x)
    def minimum(self, x: Optional[Node] = None) -> Optional[Node]:
        x = self.root if x is None else x
        if x is None:
            return None
        self._ev("min", x)
        while x.left is not None:
            x = x.left
            self._ev("min", x)
        return x

    # CLRS: TREE-MAXIMUM(x)
    def maximum(self, x: Optional[Node] = None) -> Optional[Node]:
        x = self.root if x is None else x
        if x is None:
            return None
        while x.right is not None:
            x = x.right
        return x

    # CLRS: TREE-SUCCESSOR(x)
    def successor(self, x: Node) -> Optional[Node]:
        if x.right is not None:                    # case 1: leftmost node in the right subtree
            return self.minimum(x.right)
        y = x.p                                    # case 2: climb until we arrive from a left child
        while y is not None and x is y.right:
            self._ev("up", y)
            x, y = y, y.p
        if y is not None:
            self._ev("up", y)
        return y

    # CLRS: TREE-PREDECESSOR(x) (symmetric to successor)
    def predecessor(self, x: Node) -> Optional[Node]:
        if x.left is not None:
            return self.maximum(x.left)
        y = x.p
        while y is not None and x is y.left:
            x, y = y, y.p
        return y

    # CLRS: TREE-INSERT(T, z)
    def insert(self, key, value=None) -> Node:
        z = Node(key, value)
        x, y = self.root, None                     # y trails x as its parent
        while x is not None:
            y = x
            self.stats.comparisons += 1
            self._ev("compare", x)
            x = x.left if z.key < x.key else x.right
        z.p = y
        if y is None:
            self.root = z                          # tree was empty
        elif z.key < y.key:
            y.left = z
        else:
            y.right = z
        self._ev("insert", z, y)
        return z

    # CLRS: TRANSPLANT(T, u, v): replace subtree rooted at u by subtree rooted at v
    def transplant(self, u: Node, v: Optional[Node]) -> None:
        if u.p is None:
            self.root = v
        elif u is u.p.left:
            u.p.left = v
        else:
            u.p.right = v
        if v is not None:
            v.p = u.p
        self._ev("transplant", u, v)

    # CLRS: TREE-DELETE(T, z)
    def delete(self, z: Node) -> None:
        if z.left is None:
            self.transplant(z, z.right)            # z has no left child
        elif z.right is None:
            self.transplant(z, z.left)             # z has just a left child
        else:
            y = self.minimum(z.right)              # y = z's successor
            if y is not z.right:                   # is y farther down the tree?
                self.transplant(y, y.right)        # replace y by its right child
                y.right = z.right                  # z's right child becomes y's right child
                y.right.p = y
                self._ev("link", y, y.right)
            self.transplant(z, y)                  # replace z by its successor y
            y.left = z.left                        # give z's left child to y
            y.left.p = y
            self._ev("link", y, y.left)
        self._ev("delete", z)

    # helpers ---------------------------------------------------------------
    def inorder(self) -> Iterator[Node]:
        stack, x = [], self.root
        while stack or x is not None:
            while x is not None:
                stack.append(x)
                x = x.left
            x = stack.pop()
            yield x
            x = x.right

    def keys(self) -> List:
        return [n.key for n in self.inorder()]

    def height(self, x=...) -> int:
        """Height in edges; the empty tree has height -1."""
        x = self.root if x is ... else x
        if x is None:
            return -1
        return 1 + max(self.height(x.left), self.height(x.right))


def load(path: Path):
    with open(path, newline="") as f:
        return [(r["code"], r["myr_per_unit"]) for r in csv.DictReader(f)]


def run_desk(rows, on_step=None):
    """The real-world session: build the board, look up, page, remove two codes. Returns printable lines."""
    t = BST()
    for code, rate in rows:
        t.insert(code, rate)
    out = ["Board (in order): " + " ".join(t.keys()), f"Height: {t.height()}"]
    t.on_step = on_step
    for code in ("IDR", "CHF"):
        t.stats.comparisons = 0
        n = t.search(code)
        out.append(f"Search {code}: " + (f"{n.value} MYR" if n else "not quoted") + f" ({t.stats.comparisons} comparisons)")
    out.append(f"First: {t.minimum().key}  Last: {t.maximum().key}")
    for code in ("EUR", "JPY"):
        out.append(f"Successor of {code}: {t.successor(t.search(code)).key}")
    for code in ("JPY", "KRW"):
        t.delete(t.search(code))
    out.append("After removing JPY and KRW: " + " ".join(t.keys()) + f"  Height: {t.height()}  Root: {t.root.key}")
    return out


def main() -> None:
    rows = load(Path(__file__).resolve().parents[1] / "data" / "fx_rates.csv")
    print("\n".join(run_desk(rows)))


if __name__ == "__main__":
    main()
