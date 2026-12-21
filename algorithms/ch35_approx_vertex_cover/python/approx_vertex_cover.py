"""APPROX-VERTEX-COVER (CLRS 4th ed., Section 35.1) applied to a real problem: placing
security cameras at corridor junctions of a shopping mall so that every corridor is watched.

A camera at a junction watches every corridor that ends there, so a set of junctions that
watches all corridors is a vertex cover of the floor-plan graph. Finding the smallest one is
NP-hard. APPROX-VERTEX-COVER(G): C = {}, E' = G.E; while E' is not empty, take any edge (u, v)
of E', put both u and v into C and delete from E' every edge incident on u or v.

The chosen edges form a matching, and any cover needs one endpoint of each matched edge, so
|C| = 2 |matching| <= 2 |C*|: a polynomial-time 2-approximation (CLRS Theorem 35.1).
"Any edge" is made deterministic: the first remaining edge in file order (same in Java).
The exact optimum C* is found by brute force over all subsets, to report the real ratio.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Set, Tuple

Edge = Tuple[int, int]


def approx_vertex_cover(n: int, edges: Sequence[Edge],
                        on_step: Optional[Callable] = None) -> Tuple[Set[int], List[Edge]]:
    """Return (cover C, matched edges picked). on_step(event, edge, removed) is an optional hook."""
    C: Set[int] = set()                              # CLRS: C = {}
    remaining = list(edges)                          # CLRS: E' = G.E
    picked: List[Edge] = []
    while remaining:                                 # CLRS: while E' != {}
        u, v = remaining[0]                          # CLRS: let (u, v) be an arbitrary edge of E'
        picked.append((u, v))
        C.add(u)                                     # CLRS: C = C U {u, v}
        C.add(v)
        removed = [e for e in remaining if u in e or v in e]
        remaining = [e for e in remaining if u not in e and v not in e]   # remove edges incident on u or v
        if on_step:
            on_step("pick", (u, v), removed)
    return C, picked


def is_cover(edges: Sequence[Edge], C: Set[int]) -> bool:
    return all(u in C or v in C for u, v in edges)


def optimal_vertex_cover(n: int, edges: Sequence[Edge]) -> Set[int]:
    """Exact minimum vertex cover by trying all 2^n subsets (fine for n <= 20)."""
    best = (1 << n) - 1
    for mask in range(1 << n):
        if bin(mask).count("1") < bin(best).count("1") and all(mask >> u & 1 or mask >> v & 1 for u, v in edges):
            best = mask
    return {i for i in range(n) if best >> i & 1}


def load(path: Path) -> Tuple[List[str], List[Edge]]:
    """Junctions are numbered in order of first appearance in the file."""
    names: List[str] = []
    edges: List[Edge] = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            for x in (r["from"], r["to"]):
                if x not in names:
                    names.append(x)
            edges.append((names.index(r["from"]), names.index(r["to"])))
    return names, edges


def main() -> None:
    names, edges = load(Path(__file__).resolve().parents[1] / "data" / "mall_corridors.csv")
    C, picked = approx_vertex_cover(len(names), edges)
    opt = optimal_vertex_cover(len(names), edges)
    print("Picked corridors:", ", ".join(f"{names[u]}-{names[v]}" for u, v in picked))
    print("Cameras (approx):", " ".join(sorted(names[i] for i in C)), f"= {len(C)}")
    print("Cameras (optimum):", " ".join(sorted(names[i] for i in opt)), f"= {len(opt)}")
    print(f"Ratio: {len(C)}/{len(opt)} = {len(C) / len(opt):.2f} (guarantee <= 2)")


if __name__ == "__main__":
    main()
