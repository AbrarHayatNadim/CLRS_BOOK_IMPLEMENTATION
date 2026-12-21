"""Red-black tree (CLRS 4th ed., Chapter 13) applied to a real problem:
the bid side of a stock exchange order book, kept sorted by price.

Each node is one price level (in sen). New levels are added with RB-INSERT and
levels that are fully filled or cancelled are removed with RB-DELETE. The best bid
is the maximum. Rotations and recolouring (RB-INSERT-FIXUP, RB-DELETE-FIXUP) keep
the height at most 2 lg(n + 1), so every update is O(lg n), as in Java's TreeMap.

Red-black properties (Section 13.1):
  1. every node is red or black;  2. the root is black;  3. every leaf (T.nil) is black;
  4. a red node has two black children;  5. every root-to-leaf path has the same number of black nodes.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional

RED, BLACK = "R", "B"


class Node:
    __slots__ = ("key", "value", "color", "left", "right", "p")

    def __init__(self, key, value=None, color=BLACK, nil=None):
        self.key, self.value, self.color = key, value, color
        self.left = self.right = self.p = nil


@dataclass
class Stats:
    rotations: int = 0
    recolors: int = 0
    insert_cases: tuple = (0, 0, 0)        # counts of RB-INSERT-FIXUP cases 1, 2, 3
    delete_cases: tuple = (0, 0, 0, 0)     # counts of RB-DELETE-FIXUP cases 1..4


class RBTree:
    """CLRS red-black tree with sentinel T.nil. on_step(event, info) is an optional observer hook."""

    def __init__(self, on_step: Optional[Callable] = None):
        self.nil = Node(None, color=BLACK)
        self.nil.left = self.nil.right = self.nil.p = self.nil
        self.root = self.nil
        self.on_step = on_step
        self.stats = Stats()
        self.size = 0

    def _ev(self, event, **info):
        if self.on_step:
            self.on_step(event, info)

    def _color(self, x, c):
        if x.color != c:
            self.stats.recolors += 1
        x.color = c

    def _case(self, which, k):
        lst = list(getattr(self.stats, which))
        lst[k - 1] += 1
        setattr(self.stats, which, tuple(lst))

    # ---------------------------------------------------------------- rotations
    # CLRS: LEFT-ROTATE(T, x)
    def left_rotate(self, x: Node) -> None:
        y = x.right
        x.right = y.left                     # turn y's left subtree into x's right subtree
        if y.left is not self.nil:
            y.left.p = x
        y.p = x.p                            # link x's parent to y
        if x.p is self.nil:
            self.root = y
        elif x is x.p.left:
            x.p.left = y
        else:
            x.p.right = y
        y.left = x                           # put x on y's left
        x.p = y
        self.stats.rotations += 1
        self._ev("rotate", dir="left", x=x, y=y)

    # CLRS: RIGHT-ROTATE(T, x) (mirror image)
    def right_rotate(self, x: Node) -> None:
        y = x.left
        x.left = y.right
        if y.right is not self.nil:
            y.right.p = x
        y.p = x.p
        if x.p is self.nil:
            self.root = y
        elif x is x.p.right:
            x.p.right = y
        else:
            x.p.left = y
        y.right = x
        x.p = y
        self.stats.rotations += 1
        self._ev("rotate", dir="right", x=x, y=y)

    # ---------------------------------------------------------------- queries
    def search(self, k) -> Optional[Node]:
        x = self.root
        while x is not self.nil and k != x.key:
            x = x.left if k < x.key else x.right
        return None if x is self.nil else x

    def minimum(self, x: Node) -> Node:
        while x.left is not self.nil:
            x = x.left
        return x

    def maximum(self, x: Optional[Node] = None) -> Optional[Node]:
        x = self.root if x is None else x
        if x is self.nil:
            return None
        while x.right is not self.nil:
            x = x.right
        return x

    def inorder(self) -> List[Node]:
        out, stack, x = [], [], self.root
        while stack or x is not self.nil:
            while x is not self.nil:
                stack.append(x)
                x = x.left
            x = stack.pop()
            out.append(x)
            x = x.right
        return out

    def keys(self) -> List:
        return [n.key for n in self.inorder()]

    def height(self, x: Optional[Node] = None) -> int:
        x = self.root if x is None else x
        if x is self.nil:
            return -1
        return 1 + max(self.height(x.left) if x.left is not self.nil else -1,
                       self.height(x.right) if x.right is not self.nil else -1)

    def black_height(self) -> int:
        """Black nodes on any path from the root down to T.nil, not counting the root (CLRS bh)."""
        bh, x = 0, self.root
        while x is not self.nil:
            x = x.left
            if x.color == BLACK:
                bh += 1
        return bh

    # ---------------------------------------------------------------- insert
    # CLRS: RB-INSERT(T, z)
    def insert(self, key, value=None) -> Node:
        z = Node(key, value, RED, self.nil)
        x, y = self.root, self.nil
        while x is not self.nil:              # descend as in TREE-INSERT
            y = x
            x = x.left if z.key < x.key else x.right
        z.p = y
        if y is self.nil:
            self.root = z
        elif z.key < y.key:
            y.left = z
        else:
            y.right = z
        self.size += 1
        self._ev("insert", z=z)               # z is red; z.left = z.right = T.nil
        self.insert_fixup(z)
        return z

    # CLRS: RB-INSERT-FIXUP(T, z)
    def insert_fixup(self, z: Node) -> None:
        while z.p.color == RED:
            if z.p is z.p.p.left:             # z's parent is a left child
                y = z.p.p.right               # y is z's uncle
                if y.color == RED:            # case 1: recolour and move z up two levels
                    self._case("insert_cases", 1)
                    self._color(z.p, BLACK)
                    self._color(y, BLACK)
                    self._color(z.p.p, RED)
                    self._ev("case", n=1, z=z, uncle=y)
                    z = z.p.p
                else:
                    if z is z.p.right:        # case 2: rotate to turn it into case 3
                        self._case("insert_cases", 2)
                        self._ev("case", n=2, z=z, uncle=y)
                        z = z.p
                        self.left_rotate(z)
                    self._case("insert_cases", 3)   # case 3: recolour and rotate the grandparent
                    self._color(z.p, BLACK)
                    self._color(z.p.p, RED)
                    self._ev("case", n=3, z=z, uncle=y)
                    self.right_rotate(z.p.p)
            else:                             # same as above, with "right" and "left" exchanged
                y = z.p.p.left
                if y.color == RED:
                    self._case("insert_cases", 1)
                    self._color(z.p, BLACK)
                    self._color(y, BLACK)
                    self._color(z.p.p, RED)
                    self._ev("case", n=1, z=z, uncle=y)
                    z = z.p.p
                else:
                    if z is z.p.left:
                        self._case("insert_cases", 2)
                        self._ev("case", n=2, z=z, uncle=y)
                        z = z.p
                        self.right_rotate(z)
                    self._case("insert_cases", 3)
                    self._color(z.p, BLACK)
                    self._color(z.p.p, RED)
                    self._ev("case", n=3, z=z, uncle=y)
                    self.left_rotate(z.p.p)
        if self.root.color == RED:
            self._color(self.root, BLACK)     # property 2
            self._ev("root_black")
        self._ev("fixed")

    # ---------------------------------------------------------------- delete
    # CLRS: RB-TRANSPLANT(T, u, v)
    def transplant(self, u: Node, v: Node) -> None:
        if u.p is self.nil:
            self.root = v
        elif u is u.p.left:
            u.p.left = v
        else:
            u.p.right = v
        v.p = u.p                             # unconditional: v may be T.nil

    # CLRS: RB-DELETE(T, z)
    def delete(self, z: Node) -> None:
        y = z
        y_original_color = y.color
        self._ev("delete", z=z)
        if z.left is self.nil:
            x = z.right
            self.transplant(z, z.right)
        elif z.right is self.nil:
            x = z.left
            self.transplant(z, z.left)
        else:
            y = self.minimum(z.right)         # y is z's successor
            y_original_color = y.color
            x = y.right
            if y is not z.right:
                self.transplant(y, y.right)
                y.right = z.right
                y.right.p = y
            else:
                x.p = y                       # in case x is T.nil
            self.transplant(z, y)
            y.left = z.left
            y.left.p = y
            y.color = z.color
        self.size -= 1
        self._ev("removed", z=z, x=x, y=y, black=y_original_color == BLACK)
        if y_original_color == BLACK:         # a black node moved or vanished: restore property 5
            self.delete_fixup(x)
        self._ev("fixed")

    # CLRS: RB-DELETE-FIXUP(T, x)
    def delete_fixup(self, x: Node) -> None:
        while x is not self.root and x.color == BLACK:   # x is "doubly black"
            if x is x.p.left:
                w = x.p.right                 # w is x's sibling
                if w.color == RED:            # case 1: make the sibling black
                    self._case("delete_cases", 1)
                    self._color(w, BLACK)
                    self._color(x.p, RED)
                    self._ev("dcase", n=1, x=x, w=w)
                    self.left_rotate(x.p)
                    w = x.p.right
                if w.left.color == BLACK and w.right.color == BLACK:   # case 2: push blackness up
                    self._case("delete_cases", 2)
                    self._color(w, RED)
                    self._ev("dcase", n=2, x=x, w=w)
                    x = x.p
                else:
                    if w.right.color == BLACK:                           # case 3: turn into case 4
                        self._case("delete_cases", 3)
                        self._color(w.left, BLACK)
                        self._color(w, RED)
                        self._ev("dcase", n=3, x=x, w=w)
                        self.right_rotate(w)
                        w = x.p.right
                    self._case("delete_cases", 4)                       # case 4: rotate and finish
                    self._color(w, x.p.color)
                    self._color(x.p, BLACK)
                    self._color(w.right, BLACK)
                    self._ev("dcase", n=4, x=x, w=w)
                    self.left_rotate(x.p)
                    x = self.root
            else:                             # same as above, with "right" and "left" exchanged
                w = x.p.left
                if w.color == RED:
                    self._case("delete_cases", 1)
                    self._color(w, BLACK)
                    self._color(x.p, RED)
                    self._ev("dcase", n=1, x=x, w=w)
                    self.right_rotate(x.p)
                    w = x.p.left
                if w.right.color == BLACK and w.left.color == BLACK:
                    self._case("delete_cases", 2)
                    self._color(w, RED)
                    self._ev("dcase", n=2, x=x, w=w)
                    x = x.p
                else:
                    if w.left.color == BLACK:
                        self._case("delete_cases", 3)
                        self._color(w.right, BLACK)
                        self._color(w, RED)
                        self._ev("dcase", n=3, x=x, w=w)
                        self.left_rotate(w)
                        w = x.p.left
                    self._case("delete_cases", 4)
                    self._color(w, x.p.color)
                    self._color(x.p, BLACK)
                    self._color(w.left, BLACK)
                    self._ev("dcase", n=4, x=x, w=w)
                    self.right_rotate(x.p)
                    x = self.root
        self._color(x, BLACK)

    # ---------------------------------------------------------------- invariants
    def check(self) -> int:
        """Raise AssertionError unless all five red-black properties, BST order and parent links hold.
        Returns the black-height."""
        assert self.nil.color == BLACK, "property 3: T.nil is black"
        assert self.root.color == BLACK, "property 2: root is black"
        assert self.root is self.nil or self.root.p is self.nil, "root parent is T.nil"

        def rec(x, lo, hi):
            if x is self.nil:
                return 0
            assert x.color in (RED, BLACK), "property 1"
            assert (lo is None or x.key >= lo) and (hi is None or x.key <= hi), "BST order"
            for c in (x.left, x.right):
                if c is not self.nil:
                    assert c.p is x, "parent pointer"
            if x.color == RED:
                assert x.left.color == BLACK and x.right.color == BLACK, "property 4: red node has black children"
            bl, br = rec(x.left, lo, x.key), rec(x.right, x.key, hi)
            assert bl == br, "property 5: equal black heights"
            return bl + (x.color == BLACK)
        return rec(self.root, None, None)


# -------------------------------------------------------------------- order book
def load(path: Path):
    with open(path, newline="") as f:
        return [(r["action"], int(r["price_sen"]), int(r["lots"])) for r in csv.DictReader(f)]


def fmt(sen: int) -> str:
    return f"{sen // 100}.{sen % 100:02d}"


def run_book(events, on_step=None):
    """Replay the bid-side events. 'add' creates a price level, 'fill' removes one. Returns printable lines."""
    t = RBTree(on_step)
    for action, price, lots in events:
        if action == "add":
            t.insert(price, lots)
        else:
            t.delete(t.search(price))
    best = t.maximum()
    st = t.stats
    return t, [
        "Bid levels (low to high): " + " ".join(fmt(k) for k in t.keys()),
        f"Best bid: RM{fmt(best.key)} x {best.value} lots",
        f"Levels: {t.size}  Height: {t.height()}  Black-height: {t.black_height()}",
        f"Rotations: {st.rotations}  Recolourings: {st.recolors}",
        "Insert fixup cases 1/2/3: " + "/".join(map(str, st.insert_cases))
        + "  Delete fixup cases 1/2/3/4: " + "/".join(map(str, st.delete_cases))]


def main() -> None:
    events = load(Path(__file__).resolve().parents[1] / "data" / "bid_book.csv")
    print("\n".join(run_book(events)[1]))


if __name__ == "__main__":
    main()
