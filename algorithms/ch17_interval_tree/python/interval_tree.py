"""Interval tree (CLRS 4th ed., Section 17.3) applied to a real problem:
finding meetings that clash with a requested time slot across an office floor's meeting rooms.

A red-black tree keyed on each interval's low endpoint, where every node also stores
x.max, the largest high endpoint in its subtree. INTERVAL-SEARCH(T, i) returns some
interval overlapping i in O(lg n): if the left subtree's max reaches i.low, an overlap
(if any exists) can be found on the left; otherwise only the right can hold one.
Intervals are closed, as in CLRS: [a, b] and [c, d] overlap iff a <= d and c <= b.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional

RED, BLACK = "R", "B"
NEG_INF = float("-inf")


@dataclass(frozen=True)
class Interval:
    low: int
    high: int
    name: str = ""

    def overlaps(self, other: "Interval") -> bool:
        return self.low <= other.high and other.low <= self.high


class Node:
    __slots__ = ("int", "key", "max", "color", "left", "right", "p")

    def __init__(self, interval, color, nil):
        self.int = interval
        self.key = None if interval is None else interval.low
        self.max = NEG_INF if interval is None else interval.high
        self.color = color
        self.left = self.right = self.p = nil


class IntervalTree:
    """Red-black tree augmented with x.max. on_step(event, info) is an optional observer hook."""

    def __init__(self, on_step: Optional[Callable] = None):
        self.nil = Node(None, BLACK, None)                   # T.nil.max = -infinity
        self.nil.left = self.nil.right = self.nil.p = self.nil
        self.root = self.nil
        self.on_step = on_step
        self.visited = 0

    def _ev(self, event, **info):
        if self.on_step:
            self.on_step(event, info)

    def _fix(self, x: Node) -> None:
        x.max = max(x.int.high, x.left.max, x.right.max)

    # ------------------------------------------------------------ the query
    # CLRS: INTERVAL-SEARCH(T, i)
    def interval_search(self, i: Interval) -> Optional[Node]:
        x = self.root
        self.visited = 0
        while x is not self.nil and not i.overlaps(x.int):
            self.visited += 1
            go_left = x.left is not self.nil and x.left.max >= i.low
            self._ev("search", x=x, i=i, left=go_left)
            x = x.left if go_left else x.right
        if x is not self.nil:
            self.visited += 1
            self._ev("found", x=x, i=i)
            return x
        self._ev("none", i=i)
        return None

    def interval_search_all(self, i: Interval, x: Optional[Node] = None) -> List[Interval]:
        """Every interval overlapping i, in order of low endpoint (CLRS Exercise 17.3-4 idea):
        prune a subtree when its max < i.low, and skip the right side when x.low > i.high."""
        x = self.root if x is None else x
        out: List[Interval] = []
        if x is self.nil or x.max < i.low:
            return out
        out += self.interval_search_all(i, x.left) if x.left is not self.nil else []
        if i.overlaps(x.int):
            out.append(x.int)
        if x.int.low <= i.high and x.right is not self.nil:
            out += self.interval_search_all(i, x.right)
        return out

    # ------------------------------------------------------------ rotations keep max
    def left_rotate(self, x: Node) -> None:
        y = x.right
        x.right = y.left
        if y.left is not self.nil:
            y.left.p = x
        y.p = x.p
        if x.p is self.nil:
            self.root = y
        elif x is x.p.left:
            x.p.left = y
        else:
            x.p.right = y
        y.left = x
        x.p = y
        y.max = x.max                                        # y now heads x's old subtree
        self._fix(x)
        self._ev("rotate", x=x, y=y)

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
        y.max = x.max
        self._fix(x)
        self._ev("rotate", x=x, y=y)

    # ------------------------------------------------------------ insert / delete
    # CLRS: INTERVAL-INSERT = RB-INSERT keyed on low endpoint, raising max on the way down
    def insert(self, interval: Interval) -> Node:
        z = Node(interval, RED, self.nil)
        x, y = self.root, self.nil
        while x is not self.nil:
            y = x
            x.max = max(x.max, interval.high)
            x = x.left if z.key < x.key else x.right
        z.p = y
        if y is self.nil:
            self.root = z
        elif z.key < y.key:
            y.left = z
        else:
            y.right = z
        self._ev("insert", z=z)
        while z.p.color == RED:                              # RB-INSERT-FIXUP
            if z.p is z.p.p.left:
                u = z.p.p.right
                if u.color == RED:
                    z.p.color = u.color = BLACK
                    z.p.p.color = RED
                    z = z.p.p
                else:
                    if z is z.p.right:
                        z = z.p
                        self.left_rotate(z)
                    z.p.color = BLACK
                    z.p.p.color = RED
                    self.right_rotate(z.p.p)
            else:
                u = z.p.p.left
                if u.color == RED:
                    z.p.color = u.color = BLACK
                    z.p.p.color = RED
                    z = z.p.p
                else:
                    if z is z.p.left:
                        z = z.p
                        self.right_rotate(z)
                    z.p.color = BLACK
                    z.p.p.color = RED
                    self.left_rotate(z.p.p)
        self.root.color = BLACK
        return z

    def _transplant(self, u: Node, v: Node) -> None:
        if u.p is self.nil:
            self.root = v
        elif u is u.p.left:
            u.p.left = v
        else:
            u.p.right = v
        v.p = u.p

    # CLRS: INTERVAL-DELETE = RB-DELETE, recomputing max on the path from x.p to the root
    def delete(self, z: Node) -> None:
        y, y_color = z, z.color
        if z.left is self.nil:
            x = z.right
            self._transplant(z, z.right)
        elif z.right is self.nil:
            x = z.left
            self._transplant(z, z.left)
        else:
            y = z.right
            while y.left is not self.nil:
                y = y.left
            y_color = y.color
            x = y.right
            if y is not z.right:
                self._transplant(y, y.right)
                y.right = z.right
                y.right.p = y
            else:
                x.p = y
            self._transplant(z, y)
            y.left = z.left
            y.left.p = y
            y.color = z.color
        w = x.p
        while w is not self.nil:
            self._fix(w)
            w = w.p
        self._ev("delete", z=z)
        if y_color == BLACK:                                 # RB-DELETE-FIXUP
            while x is not self.root and x.color == BLACK:
                if x is x.p.left:
                    w = x.p.right
                    if w.color == RED:
                        w.color, x.p.color = BLACK, RED
                        self.left_rotate(x.p)
                        w = x.p.right
                    if w.left.color == BLACK and w.right.color == BLACK:
                        w.color = RED
                        x = x.p
                    else:
                        if w.right.color == BLACK:
                            w.left.color, w.color = BLACK, RED
                            self.right_rotate(w)
                            w = x.p.right
                        w.color, x.p.color, w.right.color = x.p.color, BLACK, BLACK
                        self.left_rotate(x.p)
                        x = self.root
                else:
                    w = x.p.left
                    if w.color == RED:
                        w.color, x.p.color = BLACK, RED
                        self.right_rotate(x.p)
                        w = x.p.left
                    if w.right.color == BLACK and w.left.color == BLACK:
                        w.color = RED
                        x = x.p
                    else:
                        if w.left.color == BLACK:
                            w.right.color, w.color = BLACK, RED
                            self.left_rotate(w)
                            w = x.p.left
                        w.color, x.p.color, w.left.color = x.p.color, BLACK, BLACK
                        self.right_rotate(x.p)
                        x = self.root
            x.color = BLACK

    # ------------------------------------------------------------ helpers
    def find(self, interval: Interval, x: Optional[Node] = None) -> Optional[Node]:
        """Exact node holding interval. Equal low endpoints can sit on either side after rotations,
        so both subtrees are searched when the keys tie."""
        x = self.root if x is None else x
        while x is not self.nil:
            if x.int == interval:
                return x
            if interval.low == x.key:
                hit = self.find(interval, x.left) if x.left is not self.nil else None
                if hit:
                    return hit
                x = x.right
            else:
                x = x.left if interval.low < x.key else x.right
        return None

    def inorder(self) -> List[Node]:
        out, st, x = [], [], self.root
        while st or x is not self.nil:
            while x is not self.nil:
                st.append(x)
                x = x.left
            x = st.pop()
            out.append(x)
            x = x.right
        return out

    def height(self, x=None) -> int:
        x = self.root if x is None else x
        if x is self.nil:
            return -1
        return 1 + max(self.height(x.left) if x.left is not self.nil else -1,
                       self.height(x.right) if x.right is not self.nil else -1)

    def check(self) -> int:
        """Assert red-black properties, BST order on low endpoints and correct max at every node."""
        assert self.root.color == BLACK and self.nil.color == BLACK and self.nil.max == NEG_INF

        def rec(x, lo, hi):
            if x is self.nil:
                return 0
            assert (lo is None or x.key >= lo) and (hi is None or x.key <= hi), "BST order"
            assert x.max == max(x.int.high, x.left.max, x.right.max), "max field"
            for c in (x.left, x.right):
                assert c is self.nil or c.p is x, "parent pointer"
            if x.color == RED:
                assert x.left.color == BLACK and x.right.color == BLACK, "red node with red child"
            a, b = rec(x.left, lo, x.key), rec(x.right, x.key, hi)
            assert a == b, "equal black heights"
            return a + (x.color == BLACK)
        return rec(self.root, None, None)


# -------------------------------------------------------------------- meeting rooms
def to_min(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hhmm(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def span(i: Interval) -> str:
    return f"{hhmm(i.low)}-{hhmm(i.high)}"


def load(path: Path) -> List[Interval]:
    with open(path, newline="") as f:
        return [Interval(to_min(r["start"]), to_min(r["end"]), r["meeting"]) for r in csv.DictReader(f)]


MAINTENANCE = Interval(to_min("12:50"), to_min("13:10"), "IT maintenance")
FREE_SLOT = Interval(to_min("13:20"), to_min("13:50"), "Ad-hoc call")
FIRE_DRILL = Interval(to_min("10:20"), to_min("10:40"), "Fire drill")


def run(bookings, on_step=None):
    t = IntervalTree()
    for b in bookings:
        t.insert(b)
    t.on_step = on_step
    out = [f"Bookings: {len(bookings)}  Height: {t.height()}  Root max: {hhmm(t.root.max)}"]
    for q in (MAINTENANCE, FREE_SLOT):
        hit = t.interval_search(q)
        out.append(f"{q.name} {span(q)}: " + (f"clashes with {hit.int.name} {span(hit.int)}" if hit else "free")
                   + f" (visited {t.visited} nodes)")
    t.on_step = None
    allhits = t.interval_search_all(FIRE_DRILL)
    out.append(f"{FIRE_DRILL.name} {span(FIRE_DRILL)} affects: " + ", ".join(f"{b.name} {span(b)}" for b in allhits))
    t.on_step = on_step
    lunch = [b for b in bookings if b.name == "Lunch & learn"][0]
    t.delete(t.find(lunch))
    hit = t.interval_search(MAINTENANCE)
    out.append(f"After cancelling {lunch.name}: {MAINTENANCE.name} {span(MAINTENANCE)} "
               + (f"clashes with {hit.int.name}" if hit else "free") + f" (visited {t.visited} nodes)")
    return t, out


def main() -> None:
    bookings = load(Path(__file__).resolve().parents[1] / "data" / "bookings.csv")
    print("\n".join(run(bookings)[1]))


if __name__ == "__main__":
    main()
