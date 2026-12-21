"""Rooted trees with unbounded branching, left-child right-sibling representation
(CLRS 4th ed., Section 10.3), applied to a real problem: a company org chart.

Each node stores three pointers whatever its number of children:
  x.p              its parent (manager)
  x.left_child     its leftmost child (first direct report)
  x.right_sibling  the next child of its parent (next colleague)
So a tree of n nodes uses O(n) space. Adding a first child is O(1); listing a
node's children walks its sibling chain; a whole traversal is Theta(n).
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional


class TreeNode:
    __slots__ = ("key", "title", "p", "left_child", "right_sibling")

    def __init__(self, key: str, title: str = ""):
        self.key, self.title = key, title
        self.p: Optional[TreeNode] = None
        self.left_child: Optional[TreeNode] = None
        self.right_sibling: Optional[TreeNode] = None


class LCRSTree:
    def __init__(self, on_step: Optional[Callable] = None):
        self.root: Optional[TreeNode] = None
        self.nodes: Dict[str, TreeNode] = {}
        self.on_step = on_step          # on_step(event, node, info) optional hook
        self.steps = 0                  # pointer hops made by traversals

    def _emit(self, ev, x, info=None):
        if self.on_step:
            self.on_step(ev, x, info)

    def make_root(self, x: TreeNode) -> None:
        if self.root is not None:
            raise ValueError("tree already has a root")
        self.root = x
        self.nodes[x.key] = x

    def add_child(self, parent: TreeNode, x: TreeNode) -> None:
        """Make x the new leftmost child of parent: O(1)."""
        if x.p is not None or x is self.root:
            raise ValueError(f"{x.key} already has a place in the tree")
        if self._is_ancestor(x, parent):
            raise ValueError("cannot place a node under its own descendant")
        x.p = parent
        x.right_sibling = parent.left_child
        parent.left_child = x
        self.nodes[x.key] = x
        self._emit("link", x, parent)

    def _is_ancestor(self, a: TreeNode, b: TreeNode) -> bool:
        while b is not None:
            if b is a:
                return True
            b = b.p
        return False

    def children(self, x: TreeNode) -> Iterator[TreeNode]:
        """Direct children, left to right: follow left_child, then right_sibling."""
        y = x.left_child
        while y is not None:
            yield y
            y = y.right_sibling

    def descendants(self, x: TreeNode) -> Iterator[TreeNode]:
        """All proper descendants of x in preorder, Theta(size of subtree), explicit stack."""
        stack: List[tuple] = [(x.left_child, "child", x)] if x.left_child else []
        while stack:
            y, via, frm = stack.pop()
            self.steps += 1
            self._emit("visit", y, (via, frm))
            yield y
            if y.right_sibling is not None:      # pushed first, so the child's subtree comes first
                stack.append((y.right_sibling, "sibling", y))
            if y.left_child is not None:
                stack.append((y.left_child, "child", y))

    def preorder(self) -> List[str]:
        if self.root is None:
            return []
        return [self.root.key] + [y.key for y in self.descendants(self.root)]

    def headcount(self, key: str) -> int:
        """Number of people reporting (directly or indirectly) to key."""
        return sum(1 for _ in self.descendants(self.nodes[key]))

    def chain_to_root(self, key: str) -> List[str]:
        x, out = self.nodes[key], []
        while x is not None:
            out.append(x.key)
            self._emit("up", x, None)
            x = x.p
        return out

    def depth(self) -> int:
        """Number of levels (1 for a single root)."""
        best, stack = 0, [(self.root, 1)] if self.root else []
        while stack:
            x, d = stack.pop()
            best = max(best, d)
            if x.right_sibling:
                stack.append((x.right_sibling, d))
            if x.left_child:
                stack.append((x.left_child, d + 1))
        return best

    def detach(self, x: TreeNode) -> None:
        """Remove the subtree rooted at x from its parent: O(number of siblings before x)."""
        par = x.p
        if par is None:
            raise ValueError("cannot detach the root")
        if par.left_child is x:
            par.left_child = x.right_sibling
        else:
            y = par.left_child
            while y.right_sibling is not x:
                self._emit("scan", y, par)
                y = y.right_sibling
            self._emit("scan", y, par)
            y.right_sibling = x.right_sibling
        x.p = None
        x.right_sibling = None
        self._emit("unlink", x, par)

    def move(self, key: str, new_manager: str) -> None:
        """Reorganisation: x and its whole team move under new_manager."""
        x, m = self.nodes[key], self.nodes[new_manager]
        if self._is_ancestor(x, m):
            raise ValueError("cannot move a manager under their own report")
        self.detach(x)
        self.add_child(m, x)


def load(path: Path, on_step: Optional[Callable] = None) -> LCRSTree:
    """Build the tree. Rows are added in reverse so that prepending keeps the file's order."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    t = LCRSTree()
    made = {r["id"]: TreeNode(r["id"], r["title"]) for r in rows}
    for r in rows:
        if not r["manager"]:
            t.make_root(made[r["id"]])
    for r in reversed(rows):
        if r["manager"]:
            t.add_child(made[r["manager"]], made[r["id"]])
    t.on_step = on_step
    return t


def main() -> None:
    t = load(Path(__file__).resolve().parents[1] / "data" / "org_chart.csv")
    print("Preorder:", ", ".join(t.preorder()))
    heads = [k for k in t.children(t.root)]
    print("Headcount:", ", ".join(f"{h.key} {t.headcount(h.key)}" for h in heads))
    print("Chain FE:", " > ".join(t.chain_to_root("FE")), f" Levels: {t.depth()}")
    t.move("TRS", "COO")
    print("After moving TRS under COO:", ", ".join(f"{h.key} {t.headcount(h.key)}" for h in heads))


if __name__ == "__main__":
    main()
