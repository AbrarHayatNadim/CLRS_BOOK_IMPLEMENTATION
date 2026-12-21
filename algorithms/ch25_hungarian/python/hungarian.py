"""Hungarian algorithm for the assignment problem (CLRS 4th ed., Section 25.3) applied to a real problem:
assign five auditors to five client sites so that the total travel cost is as small as possible.

CLRS states the algorithm for a maximum-weight perfect matching with a feasible vertex labelling h
(l.h + r.h >= w(l, r)). Minimising cost is the same problem with w = -cost; writing y = -h gives the form
used here: labels y with y(l) + y(r) <= cost(l, r) for every pair, and the *equality subgraph* G_y of the
pairs with slack cost(l, r) - y(l) - y(r) = 0.

HUNGARIAN(G):
  y(l) = min_r cost(l, r) for l in L, y(r) = 0 for r in R          (CLRS: l.h = max_r w(l, r), r.h = 0)
  M = a greedy matching in G_y
  while M is not perfect: P = FIND-AUGMENTING-PATH(G, M, y); M = M ⊕ P
FIND-AUGMENTING-PATH: breadth-first search in G_y from the free vertices of L, keeping the explored sets
F_L, F_R and, for each r not in F_R, r.σ = the smallest slack from F_L to r (with r.π the vertex achieving
it). When the search is stuck, let δ = min σ over R - F_R and relabel: y(l) += δ for l in F_L and
y(r) -= δ for r in F_R (CLRS: l.h -= δ, r.h += δ). Matched and explored pairs stay tight, the labelling
stays feasible, and at least one new pair becomes tight, so the search continues. It ends at a free r.
Each augmentation costs O(n^2), so the algorithm runs in O(n^3) time. When M is perfect it is optimal:
its cost equals sum(y), and every perfect matching costs at least sum(y) (feasibility of y).

Deterministic order shared with the Java version: vertices are scanned in index order; the greedy matching
gives each l, in order, the first free r with slack 0; the BFS queue is FIFO.
"""
from __future__ import annotations

import csv
from collections import deque
from pathlib import Path
from typing import Callable, List, Optional, Tuple

NIL = -1


def hungarian(cost: List[List[int]], on_step: Optional[Callable] = None):
    """Return (mate_l, total cost, y_l, y_r, number of relabels). on_step(event, info, state) with events
    "init", "greedy", "relabel" (info = (delta, F_L, F_R)), "augment" (info = path as [(l, r), ...])."""
    n = len(cost)
    yl = [min(row) for row in cost] if n else []          # CLRS: l.h = max w(l, r)
    yr = [0] * n                                          # CLRS: r.h = 0
    mate_l, mate_r = [NIL] * n, [NIL] * n
    state = {"yl": yl, "yr": yr, "mate_l": mate_l, "mate_r": mate_r}

    def slack(l, r):
        return cost[l][r] - yl[l] - yr[r]

    if on_step:
        on_step("init", None, state)
    for l in range(n):                                    # greedy matching in the equality subgraph
        for r in range(n):
            if slack(l, r) == 0 and mate_r[r] == NIL:
                mate_l[l], mate_r[r] = r, l
                break
    if on_step:
        on_step("greedy", None, state)
    relabels = 0
    while sum(1 for x in mate_l if x != NIL) < n:         # CLRS: while M is not a perfect matching
        # ---- FIND-AUGMENTING-PATH(G, M, y)
        FL, FR = [], set()
        sigma, pi = [float("inf")] * n, [NIL] * n
        Q = deque()

        def add_left(l):
            FL.append(l)
            Q.append(l)
            for r in range(n):
                if r not in FR and slack(l, r) < sigma[r]:
                    sigma[r], pi[r] = slack(l, r), l

        for l in range(n):
            if mate_l[l] == NIL:
                add_left(l)
        end = NIL
        while end == NIL:
            if Q:
                u = Q.popleft()
                for r in range(n):
                    if r in FR or slack(u, r) != 0:
                        continue
                    pi[r] = u                             # tight edge (u, r) of G_y
                    if mate_r[r] == NIL:
                        end = r
                        break
                    FR.add(r)
                    add_left(mate_r[r])
            else:                                         # stuck: relabel
                delta = min(sigma[r] for r in range(n) if r not in FR)
                for l in FL:
                    yl[l] += delta
                for r in FR:
                    yr[r] -= delta
                for r in range(n):
                    if r not in FR:
                        sigma[r] -= delta
                relabels += 1
                if on_step:
                    on_step("relabel", (delta, list(FL), sorted(FR)), state)
                for r in range(n):                        # newly tight edges (pi[r], r)
                    if r not in FR and sigma[r] == 0:
                        if mate_r[r] == NIL:
                            end = r
                            break
                        FR.add(r)
                        add_left(mate_r[r])
        # ---- walk back along pi and flip: M = M ⊕ P
        path, r = [], end
        while r != NIL:
            l = pi[r]
            path.append((l, r))
            r = mate_l[l]                                 # NIL when l is the free start
        for l, r in path:
            mate_l[l], mate_r[r] = r, l
        if on_step:
            on_step("augment", path[::-1], state)
    total = sum(cost[l][mate_l[l]] for l in range(n))
    return mate_l, total, yl, yr, relabels


def load(path: Path) -> Tuple[List[str], List[str], List[List[int]]]:
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    sites = rows[0][1:]
    auditors = [r[0] for r in rows[1:]]
    cost = [[int(x) for x in r[1:]] for r in rows[1:]]
    return auditors, sites, cost


def main() -> None:
    auditors, sites, cost = load(Path(__file__).resolve().parents[1] / "data" / "travel_cost.csv")
    mate, total, yl, yr, relabels = hungarian(cost)
    print("Assignment:", ", ".join(f"{a}->{sites[mate[i]]} ({cost[i][mate[i]]})" for i, a in enumerate(auditors)))
    print(f"Total travel cost: RM {total}  Label sum: {sum(yl) + sum(yr)}  Relabels: {relabels}")


if __name__ == "__main__":
    main()
