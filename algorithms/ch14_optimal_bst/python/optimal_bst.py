"""Optimal binary search tree (CLRS 4th ed., Section 14.5) applied to a real problem:
a spell-checker's lookup tree for banking chat, where frequent words should be found fastest.

OPTIMAL-BST(p, q, n)    e[i][j] = expected search cost of an optimal BST for keys k_i..k_j,
                        w[i][j] = total probability of that subtree, root[i][j] = its best root
CONSTRUCT-OPTIMAL-BST   (Exercise 14.5-1) rebuilds the tree from root[][]

The weights are integers (searches per 100 lookups) so the arithmetic is exact;
divide e by the total weight to get expected comparisons per lookup.
p[k] (0-based) is the weight of key k_{k+1}; q[k] is the weight of dummy key d_k (a miss between keys).
The tables keep the CLRS indices: e[i][j] for 1 <= i <= n + 1 and i - 1 <= j <= n, so e[i][i - 1] is
the empty subtree that holds only d_{i-1}.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple, Union

Tree = Union[Tuple[int, "Tree", "Tree"], int]      # (key index r, left, right) or a dummy index d


@dataclass
class Counter:
    checks: int = 0     # candidate roots examined


def optimal_bst(p: Sequence[int], q: Sequence[int], cnt: Optional[Counter] = None,
                on_step: Optional[Callable] = None):
    """CLRS: OPTIMAL-BST(p, q, n). Returns (e, w, root) with CLRS indices.
    on_step(event, i, j, r, t, e, w, root) is an optional hook: events 'try' and 'set'."""
    n = len(p)
    if len(q) != n + 1:
        raise ValueError("need n + 1 miss weights")
    P = [0] + list(p)                               # P[i] = CLRS p_i, so P[0] is unused
    e = [[0] * (n + 1) for _ in range(n + 2)]
    w = [[0] * (n + 1) for _ in range(n + 2)]
    root = [[0] * (n + 1) for _ in range(n + 2)]
    for i in range(1, n + 2):                       # empty subtrees: only the dummy key d_{i-1}
        e[i][i - 1] = q[i - 1]
        w[i][i - 1] = q[i - 1]
    for l in range(1, n + 1):                       # CLRS: for l = 1 to n (subtree size)
        for i in range(1, n - l + 2):
            j = i + l - 1
            e[i][j] = None                          # CLRS: e[i, j] = infinity
            w[i][j] = w[i][j - 1] + P[j] + q[j]
            for r in range(i, j + 1):               # CLRS: for r = i to j (try every root)
                t = e[i][r - 1] + e[r + 1][j] + w[i][j]
                if cnt:
                    cnt.checks += 1
                if on_step:
                    on_step("try", i, j, r, t, e, w, root)
                if e[i][j] is None or t < e[i][j]:  # strict: the first best root wins ties
                    e[i][j] = t
                    root[i][j] = r
            if on_step:
                on_step("set", i, j, root[i][j], e[i][j], e, w, root)
    return e, w, root


def construct_optimal_bst(root, i: int, j: int) -> Tree:
    """CLRS Exercise 14.5-1: CONSTRUCT-OPTIMAL-BST. Dummy leaf d_j appears where j < i."""
    if j < i:
        return j                                    # the dummy key d_{i-1} = d_j
    r = root[i][j]
    return (r, construct_optimal_bst(root, i, r - 1), construct_optimal_bst(root, r + 1, j))


def tree_cost(t: Tree, p: Sequence[int], q: Sequence[int], depth: int = 0) -> int:
    """Sum over all keys and dummies of (depth + 1) * weight: the definition of expected cost (times the total)."""
    if isinstance(t, int):
        return (depth + 1) * q[t]
    r, left, right = t
    return (depth + 1) * p[r - 1] + tree_cost(left, p, q, depth + 1) + tree_cost(right, p, q, depth + 1)


def middle_tree(i: int, j: int) -> Tree:
    """The 'balanced' alternative: always root at the middle key."""
    if j < i:
        return j
    r = (i + j) // 2
    return (r, middle_tree(i, r - 1), middle_tree(r + 1, j))


def show(t: Tree, words: Sequence[str]) -> str:
    """card(bank, loan(fee, rate)): a key with its non-empty subtrees."""
    if isinstance(t, int):
        return ""
    r, left, right = t
    kids = [show(left, words), show(right, words)]
    if not any(kids):
        return words[r - 1]
    return f"{words[r - 1]}({', '.join(k if k else '-' for k in kids)})"


def per_lookup(cost: int, total: int) -> str:
    """Exact decimal with two places, e.g. 253 / 100 -> '2.53' (integer arithmetic, same as Java)."""
    hundredths = (cost * 100 + total // 2) // total
    return f"{hundredths // 100}.{hundredths % 100:02d}"


@dataclass(frozen=True)
class Lookups:
    words: List[str]
    p: List[int]
    q: List[int]
    misses: List[str]


def load(path: Path) -> Lookups:
    words, p, q, misses = [], [], [], []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["kind"] == "key":
                words.append(r["label"]); p.append(int(r["per_100_lookups"]))
            else:
                q.append(int(r["per_100_lookups"])); misses.append(r["example"])
    if words != sorted(words) or len(q) != len(p) + 1:
        raise ValueError("keys must be sorted and interleaved with n + 1 misses")
    return Lookups(words, p, q, misses)


def main() -> None:
    d = load(Path(__file__).resolve().parents[1] / "data" / "spellcheck_lookups.csv")
    n, total = len(d.words), sum(d.p) + sum(d.q)
    c = Counter()
    e, w, root = optimal_bst(d.p, d.q, c)
    tree = construct_optimal_bst(root, 1, n)
    mid = tree_cost(middle_tree(1, n), d.p, d.q)
    print("Words: " + " ".join(d.words))
    print(f"Expected cost: {per_lookup(e[1][n], total)} comparisons per lookup (e[1,{n}] = {e[1][n]} per {total})")
    print(f"Root: {d.words[root[1][n] - 1]}")
    print(f"Tree: {show(tree, d.words)}")
    print(f"Middle-root tree: {per_lookup(mid, total)} comparisons per lookup")
    print(f"Subproblems: {n * (n + 1) // 2}  Root checks: {c.checks}")


if __name__ == "__main__":
    main()
