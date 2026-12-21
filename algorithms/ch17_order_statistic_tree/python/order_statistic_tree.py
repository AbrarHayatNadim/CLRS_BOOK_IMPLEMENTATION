"""Order-statistic tree (CLRS 4th ed., Section 17.1) applied to a real problem:
a live leaderboard for a university trading challenge.

A red-black tree (Chapter 13) where every node also stores x.size, the number of
nodes in its subtree. With sizes, OS-SELECT(x, i) finds the i-th smallest key and
OS-RANK(T, x) finds a node's position, both in O(lg n). Sizes are maintained during
insertion (incremented on the way down), deletion (fixed on the path up) and in both
rotations (O(1) each), so updates stay O(lg n) (Theorem 17.1).

Keys are (-return, team), so the i-th smallest key is the i-th best team.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Callable, List, Optional

RED, BLACK = "R", "B"


class Node:
    __slots__ = ("key", "color", "size", "left", "right", "p")

    def __init__(self, key, color, nil, size=1):
        self.key, self.color, self.size = key, color, size
        self.left = self.right = self.p = nil


class OSTree:
    """Red-black tree augmented with subtree sizes. on_step(event, info) is an optional observer hook."""

    def __init__(self, on_step: Optional[Callable] = None):
        self.nil = Node(None, BLACK, None, size=0)            # T.nil.size = 0
        self.nil.left = self.nil.right = self.nil.p = self.nil
        self.root = self.nil
        self.on_step = on_step
        self.rotations = 0

    def _ev(self, event, **info):
        if self.on_step:
            self.on_step(event, info)

    # ------------------------------------------------------------ order statistics
    # CLRS: OS-SELECT(x, i): the node with the i-th smallest key in the subtree rooted at x
    def os_select(self, x: Node, i: int) -> Node:
        if not 1 <= i <= x.size:
            raise IndexError(i)
        r = x.left.size + 1                    # rank of x within the subtree rooted at x
        self._ev("select", x=x, i=i, r=r)
        if i == r:
            return x
        if i < r:
            return self.os_select(x.left, i)
        return self.os_select(x.right, i - r)

    # CLRS: OS-RANK(T, x): position of x in the in-order walk of T
    def os_rank(self, x: Node) -> int:
        r = x.left.size + 1                    # rank of x within its own subtree
        y = x
        self._ev("rank", y=y, r=r, add=None)
        while y is not self.root:
            if y is y.p.right:                 # everything in the left sibling subtree and y.p come first
                r += y.p.left.size + 1
                self._ev("rank", y=y.p, r=r, add=y.p.left.size + 1)
            else:
                self._ev("rank", y=y.p, r=r, add=0)
            y = y.p
        return r

    # ------------------------------------------------------------ rotations keep sizes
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
        y.size = x.size                                      # CLRS 17.1: two extra lines
        x.size = x.left.size + x.right.size + 1
        self.rotations += 1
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
        y.size = x.size
        x.size = x.left.size + x.right.size + 1
        self.rotations += 1
        self._ev("rotate", x=x, y=y)

    # ------------------------------------------------------------ insert
    # CLRS: RB-INSERT with x.size = x.size + 1 for each node on the way down
    def insert(self, key) -> Node:
        z = Node(key, RED, self.nil)
        x, y = self.root, self.nil
        while x is not self.nil:
            y = x
            x.size += 1                                      # z will be in x's subtree
            x = x.left if z.key < x.key else x.right
        z.p = y
        if y is self.nil:
            self.root = z
        elif z.key < y.key:
            y.left = z
        else:
            y.right = z
        self._ev("insert", z=z)
        self._insert_fixup(z)
        return z

    def _insert_fixup(self, z: Node) -> None:              # CLRS: RB-INSERT-FIXUP (unchanged)
        while z.p.color == RED:
            if z.p is z.p.p.left:
                y = z.p.p.right
                if y.color == RED:
                    z.p.color = y.color = BLACK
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
                y = z.p.p.left
                if y.color == RED:
                    z.p.color = y.color = BLACK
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

    # ------------------------------------------------------------ delete
    def _transplant(self, u: Node, v: Node) -> None:
        if u.p is self.nil:
            self.root = v
        elif u is u.p.left:
            u.p.left = v
        else:
            u.p.right = v
        v.p = u.p

    def _minimum(self, x: Node) -> Node:
        while x.left is not self.nil:
            x = x.left
        return x

    # CLRS: RB-DELETE, then fix sizes on the path from x.p to the root (Section 17.1), then RB-DELETE-FIXUP
    def delete(self, z: Node) -> None:
        y, y_color = z, z.color
        if z.left is self.nil:
            x = z.right
            self._transplant(z, z.right)
        elif z.right is self.nil:
            x = z.left
            self._transplant(z, z.left)
        else:
            y = self._minimum(z.right)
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
        w = x.p                                              # lowest node whose subtree lost a node
        while w is not self.nil:
            w.size = w.left.size + w.right.size + 1
            w = w.p
        self._ev("delete", z=z)
        if y_color == BLACK:
            self._delete_fixup(x)

    def _delete_fixup(self, x: Node) -> None:               # CLRS: RB-DELETE-FIXUP (unchanged)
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
    def search(self, k) -> Optional[Node]:
        x = self.root
        while x is not self.nil and k != x.key:
            x = x.left if k < x.key else x.right
        return None if x is self.nil else x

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
        """Assert red-black properties, BST order and correct sizes at every node. Returns black-height."""
        assert self.root.color == BLACK and self.nil.color == BLACK and self.nil.size == 0

        def rec(x, lo, hi):
            if x is self.nil:
                return 0
            assert (lo is None or x.key >= lo) and (hi is None or x.key <= hi), "BST order"
            assert x.size == x.left.size + x.right.size + 1, "size field"
            for c in (x.left, x.right):
                assert c is self.nil or c.p is x, "parent pointer"
            if x.color == RED:
                assert x.left.color == BLACK and x.right.color == BLACK, "red node with red child"
            a, b = rec(x.left, lo, x.key), rec(x.right, x.key, hi)
            assert a == b, "equal black heights"
            return a + (x.color == BLACK)
        return rec(self.root, None, None)


# -------------------------------------------------------------------- leaderboard
def pct(bp: int) -> str:
    return f"{bp / 100:+.2f}%"


def load(path: Path):
    with open(path, newline="") as f:
        return [(r["event"], r["team"], int(r["return_bp"])) for r in csv.DictReader(f)]


class Leaderboard:
    def __init__(self, on_step=None):
        self.t = OSTree(on_step)
        self.score = {}

    def post(self, team: str, bp: int) -> None:
        """Join or update: an update is RB-DELETE of the old entry plus RB-INSERT of the new one."""
        if team in self.score:
            self.t.delete(self.t.search((-self.score[team], team)))
        self.score[team] = bp
        self.t.insert((-bp, team))

    def kth(self, k: int):
        key = self.t.os_select(self.t.root, k).key
        return key[1], -key[0]

    def rank(self, team: str) -> int:
        return self.t.os_rank(self.t.search((-self.score[team], team)))


def run(events, on_step=None):
    lb = Leaderboard(on_step)
    joins = [e for e in events if e[0] == "join"]
    updates = [e for e in events if e[0] == "update"]
    for _, team, bp in joins:
        lb.post(team, bp)
    n = lb.t.root.size
    team6, bp6 = lb.kth(6)
    out = [f"Teams: {n}  Height: {lb.t.height()}",
           f"6th place (last finals spot): {team6} {pct(bp6)}",
           f"Rank of DU: {lb.rank('DU')} of {n}"]
    for _, team, bp in updates:
        lb.post(team, bp)
        out.append(f"After {team} posts {pct(bp)}: rank of {team} {lb.rank(team)}, rank of DU {lb.rank('DU')}, "
                   f"6th place {lb.kth(6)[0]}")
    out.append("Top 3: " + ", ".join(lb.kth(k)[0] for k in (1, 2, 3)) + f"  Rotations: {lb.t.rotations}")
    return lb, out


def main() -> None:
    events = load(Path(__file__).resolve().parents[1] / "data" / "leaderboard.csv")
    print("\n".join(run(events)[1]))


if __name__ == "__main__":
    main()
