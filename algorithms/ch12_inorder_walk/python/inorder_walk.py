"""Inorder tree walk (CLRS 4th ed., Section 12.1) applied to a real problem:
printing a branch's end-of-day account report in account-number order from its BST index.

INORDER-TREE-WALK(x): walk the left subtree, print x, walk the right subtree.
Because of the binary-search-tree property this prints the keys in sorted order,
in Θ(n) time for n nodes (Theorem 12.1). Preorder (root first) and postorder
(root last) walks are included for comparison: preorder is a shape-preserving backup
order, and postorder computes subtree totals bottom-up.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional


@dataclass(eq=False)
class Node:
    key: int
    balance: int = 0
    left: Optional["Node"] = None
    right: Optional["Node"] = None
    p: Optional["Node"] = None


def tree_insert(root: Optional[Node], z: Node) -> Node:
    """CLRS TREE-INSERT; returns the (possibly new) root."""
    y, x = None, root
    while x is not None:
        y = x
        x = x.left if z.key < x.key else x.right
    z.p = y
    if y is None:
        return z
    if z.key < y.key:
        y.left = z
    else:
        y.right = z
    return root


def build(rows) -> Optional[Node]:
    root = None
    for key, bal in rows:
        root = tree_insert(root, Node(key, bal))
    return root


# CLRS: INORDER-TREE-WALK(x)
def inorder_tree_walk(x: Optional[Node], visit: Callable[[Node], None],
                      on_step: Optional[Callable] = None, depth: int = 0) -> None:
    """Recursive walk exactly as in CLRS. on_step(event, node, depth): 'enter', 'visit', 'leave'."""
    if x is not None:
        if on_step:
            on_step("enter", x, depth)
        inorder_tree_walk(x.left, visit, on_step, depth + 1)
        if on_step:
            on_step("visit", x, depth)
        visit(x)                                       # CLRS: print x.key
        inorder_tree_walk(x.right, visit, on_step, depth + 1)
        if on_step:
            on_step("leave", x, depth)


def inorder_iterative(root: Optional[Node]) -> List[Node]:
    """Same order with an explicit stack (CLRS Exercise 12.1-3 idea): no recursion limit."""
    out, stack, x = [], [], root
    while stack or x is not None:
        while x is not None:
            stack.append(x)
            x = x.left
        x = stack.pop()
        out.append(x)
        x = x.right
    return out


# CLRS: PREORDER-TREE-WALK(x)
def preorder(x: Optional[Node], out: List[Node]) -> List[Node]:
    if x is not None:
        out.append(x)
        preorder(x.left, out)
        preorder(x.right, out)
    return out


# CLRS: POSTORDER-TREE-WALK(x)
def postorder(x: Optional[Node], out: List[Node]) -> List[Node]:
    if x is not None:
        postorder(x.left, out)
        postorder(x.right, out)
        out.append(x)
    return out


def subtree_total(x: Optional[Node]) -> int:
    """Postorder aggregate: total balance held under x."""
    return 0 if x is None else subtree_total(x.left) + subtree_total(x.right) + x.balance


def height(x: Optional[Node]) -> int:
    return -1 if x is None else 1 + max(height(x.left), height(x.right))


def load(path: Path):
    with open(path, newline="") as f:
        return [(int(r["account_no"]), int(r["balance_rm"])) for r in csv.DictReader(f)]


def report(rows) -> List[str]:
    root = build(rows)
    lines: List[Node] = []
    inorder_tree_walk(root, lines.append)
    total = sum(n.balance for n in lines)
    return ["Report: " + ", ".join(f"{n.key} RM{n.balance}" for n in lines),
            f"Accounts: {len(lines)}  Total: RM{total}  Height: {height(root)}",
            "Preorder (backup): " + " ".join(str(n.key) for n in preorder(root, [])),
            "Postorder: " + " ".join(str(n.key) for n in postorder(root, [])),
            f"Left subtree total: RM{subtree_total(root.left)}  Right subtree total: RM{subtree_total(root.right)}"]


def main() -> None:
    rows = load(Path(__file__).resolve().parents[1] / "data" / "accounts.csv")
    print("\n".join(report(rows)))


if __name__ == "__main__":
    main()
