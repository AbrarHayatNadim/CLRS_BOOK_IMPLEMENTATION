"""Hopcroft-Karp algorithm (CLRS 4th ed., Section 25.1) applied to a real problem: assigning final-year
students to supervised project slots they applied for, as many as possible.

HOPCROFT-KARP(G): M = empty; repeat: let P = {P1, ..., Pk} be a maximal set of vertex-disjoint shortest
M-augmenting paths; M = M ⊕ (P1 ∪ ... ∪ Pk); until P is empty. Return M.

Finding P (one phase, O(E) time), as described in CLRS 25.1:
  1. Direct the edges: an unmatched edge goes L -> R, a matched edge goes R -> L (the graph G_M).
  2. Breadth-first search from all unmatched vertices of L builds a layered dag H; stop after the first
     layer q that contains an unmatched vertex of R (so q is the length of a shortest augmenting path).
  3. Depth-first search in the transpose H^T from each unmatched vertex of R in layer q, going back one
     layer at a time to an unmatched vertex of L in layer 0. Every vertex visited is removed (marked), so
     the paths found are vertex-disjoint and the set is maximal.
There are O(sqrt(V)) phases, so the total time is O(E sqrt(V)).

Deterministic order shared with the Java version: BFS starts from free L vertices in index order and scans
each L vertex's neighbours in file order; the DFS starts from free R vertices of layer q in index order and
tries predecessors l in index order.
"""
from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

INF = float("inf")
NIL = -1


def find_paths(nl: int, nr: int, adj: List[List[int]], mate_l: List[int], mate_r: List[int]):
    """One phase: return (paths, layer_l, layer_r, q). Each path is a vertex list [l0, r0, l1, r1, ..., rk]
    from a free L vertex to a free R vertex."""
    layer_l = [INF] * nl
    layer_r = [INF] * nr
    q = deque()
    for l in range(nl):                                   # layer 0: all unmatched L vertices
        if mate_l[l] == NIL:
            layer_l[l] = 0
            q.append(l)
    found = INF                                           # q, the layer of the first free R vertex
    while q:
        l = q.popleft()
        if layer_l[l] + 1 > found:                        # do not grow layers past q
            break
        for r in adj[l]:
            if mate_l[l] == r or layer_r[r] != INF:       # only unmatched edges L -> R, new vertices
                continue
            layer_r[r] = layer_l[l] + 1
            if mate_r[r] == NIL:
                found = min(found, layer_r[r])            # an unmatched R vertex: last layer is q
            elif found == INF:
                l2 = mate_r[r]                            # matched edge R -> L
                layer_l[l2] = layer_r[r] + 1
                q.append(l2)
    if found == INF:
        return [], layer_l, layer_r, None
    # predecessors in H: for r, the L vertices one layer earlier joined by an unmatched edge
    preds: List[List[int]] = [[] for _ in range(nr)]
    for l in range(nl):
        for r in adj[l]:
            if mate_l[l] != r and layer_l[l] != INF and layer_r[r] == layer_l[l] + 1:
                preds[r].append(l)
    used_l = [False] * nl
    used_r = [False] * nr

    def dfs_r(r: int) -> Optional[List[int]]:             # DFS in H^T from r back to layer 0
        used_r[r] = True
        for l in sorted(preds[r]):
            if used_l[l]:
                continue
            used_l[l] = True
            if layer_l[l] == 0:
                return [l, r]
            r2 = mate_l[l]                                # back along the matched edge (layer - 1)
            if not used_r[r2] and layer_r[r2] == layer_l[l] - 1:
                tail = dfs_r(r2)
                if tail is not None:
                    return tail + [l, r]
        return None

    paths = []
    for r in range(nr):
        if mate_r[r] == NIL and layer_r[r] == found and not used_r[r]:
            p = dfs_r(r)
            if p is not None:
                paths.append(p)
    return paths, layer_l, layer_r, found


def hopcroft_karp(nl: int, nr: int, pairs: List[Tuple[int, int]], on_step: Optional[Callable] = None):
    """Return (matching as sorted (l, r) list, list of phases; each phase = list of augmenting paths).
    on_step(event, info, mate_l, mate_r): "layers" (info = (paths, layer_l, layer_r, q)) and "flip" (paths)."""
    adj: List[List[int]] = [[] for _ in range(nl)]
    for l, r in pairs:
        if r not in adj[l]:
            adj[l].append(r)
    mate_l, mate_r = [NIL] * nl, [NIL] * nr               # CLRS: M = empty
    phases = []
    while True:                                           # CLRS: repeat
        res = find_paths(nl, nr, adj, mate_l, mate_r)
        paths = res[0]
        if not paths:                                     # CLRS: until P is empty
            break
        if on_step:
            on_step("layers", res, mate_l, mate_r)
        for p in paths:                                   # CLRS: M = M ⊕ (P1 ∪ ... ∪ Pk)
            for k in range(0, len(p), 2):
                l, r = p[k], p[k + 1]
                mate_l[l], mate_r[r] = r, l
        phases.append(paths)
        if on_step:
            on_step("flip", paths, mate_l, mate_r)
    return sorted((l, r) for l, r in enumerate(mate_l) if r != NIL), phases


@dataclass
class Instance:
    students: List[str]
    projects: List[str]
    pairs: List[Tuple[int, int]]


def load(path: Path) -> Instance:
    st: List[str] = []
    pr: List[str] = []
    si: Dict[str, int] = {}
    pi: Dict[str, int] = {}
    pairs = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            a, b = row["student"], row["project"]
            if a not in si:
                si[a] = len(st)
                st.append(a)
            if b not in pi:
                pi[b] = len(pr)
                pr.append(b)
            pairs.append((si[a], pi[b]))
    return Instance(st, pr, pairs)


def main() -> None:
    inst = load(Path(__file__).resolve().parents[1] / "data" / "applications.csv")
    M, phases = hopcroft_karp(len(inst.students), len(inst.projects), inst.pairs)
    for k, paths in enumerate(phases, 1):
        print(f"Phase {k}: {len(paths)} path(s) of length {len(paths[0]) - 1}: " +
              "; ".join("-".join(inst.students[x] if i % 2 == 0 else inst.projects[x] for i, x in enumerate(p))
                        for p in paths))
    print("Matching:", ", ".join(f"{inst.students[l]}->{inst.projects[r]}" for l, r in M))
    print(f"Students placed: {len(M)} of {len(inst.students)}  Phases: {len(phases)}")


if __name__ == "__main__":
    main()
