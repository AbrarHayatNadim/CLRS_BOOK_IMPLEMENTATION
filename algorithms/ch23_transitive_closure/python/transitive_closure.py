"""Transitive closure (CLRS 4th ed., Section 23.2) applied to a real problem: in a finance
department's approval hierarchy, who can approve whom, directly or through a chain of delegation?

TRANSITIVE-CLOSURE(G, n) is Floyd-Warshall with OR and AND in place of min and +:
    t_ij^(0) = 1 if i = j or (i, j) is an edge, else 0
    t_ij^(k) = t_ij^(k-1) OR (t_ik^(k-1) AND t_kj^(k-1))
Indices are 0-based (CLRS: 1..n). The update is done in place, which is safe because round k
never changes row k or column k.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple


@dataclass
class Graph:
    names: List[str]
    edges: List[Tuple[int, int]] = field(default_factory=list)


def transitive_closure(n: int, edges, on_step: Optional[Callable] = None):
    """CLRS TRANSITIVE-CLOSURE. Returns (T, added) where T is an n x n 0/1 matrix and added[k]
    counts entries that became 1 in round k. on_step("round", info) / ("set", info) hooks."""
    T = [[1 if i == j else 0 for j in range(n)] for i in range(n)]      # CLRS: t_ii = 1
    for u, v in edges:
        T[u][v] = 1                                                     # CLRS: t_ij = 1 if (i, j) in E
    added = []
    for k in range(n):                                                  # CLRS: for k = 1 to n
        if on_step:
            on_step("round", {"k": k, "T": T})
        c = 0
        for i in range(n):
            if not T[i][k]:
                continue
            for j in range(n):
                if T[k][j] and not T[i][j]:                            # t_ij = t_ij OR (t_ik AND t_kj)
                    T[i][j] = 1
                    c += 1
                    if on_step:
                        on_step("set", {"k": k, "i": i, "j": j, "T": T})
        added.append(c)
    return T, added


def mutual_pairs(T) -> List[Tuple[int, int]]:
    """Pairs i < j that can each approve the other: a segregation-of-duties red flag."""
    n = len(T)
    return [(i, j) for i in range(n) for j in range(i + 1, n) if T[i][j] and T[j][i]]


def load(path: Path) -> Graph:
    names: List[str] = []
    raw = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            for x in (row["approver"], row["approves"]):
                if x not in names:
                    names.append(x)
            raw.append((row["approver"], row["approves"]))
    return Graph(names, [(names.index(a), names.index(b)) for a, b in raw])


def report(g: Graph) -> List[str]:
    N, n = g.names, len(g.names)
    T, added = transitive_closure(n, g.edges)
    out = ["Can approve (row approves column, 1 = yes):", "     " + "".join(f"{v:>5}" for v in N)]
    for i in range(n):
        out.append(f"{N[i]:<5}" + "".join(f"{x:>5}" for x in T[i]))
    direct = len(set((u, v) for u, v in g.edges if u != v))
    total = sum(T[i][j] for i in range(n) for j in range(n) if i != j)
    out.append(f"Direct rights: {direct}  Total rights after closure: {total}  New indirect rights: {total - direct}")
    out.append("New 1s per round k: " + ", ".join(f"{N[k]}={c}" for k, c in enumerate(added)))
    for i in range(n):
        who = [N[j] for j in range(n) if j != i and T[i][j]]
        out.append(f"{N[i]} can approve: {' '.join(who) if who else '(nobody)'}")
    flags = mutual_pairs(T)
    out.append("Mutual approvers (SoD risk): " + (", ".join(f"{N[a]}-{N[b]}" for a, b in flags) if flags else "none"))
    return out


def main() -> None:
    g = load(Path(__file__).resolve().parents[1] / "data" / "approval_rights.csv")
    print("\n".join(report(g)))


if __name__ == "__main__":
    main()
