"""MOVE-TO-FRONT for a self-organising list (CLRS 4th ed., Section 27.2), applied to a real problem: ordering a
banking app's saved-payee list so that the payees a customer uses most need the least scrolling.

Cost model (as in CLRS 27.2): accessing the element at position i (1-based) costs i; afterwards the list may be
rearranged by swapping adjacent elements, each swap (transposition) costing 1.
  MOVE-TO-FRONT: after accessing x at position i, move x to the front with i - 1 transpositions: cost 2i - 1.
Comparisons:
  * STATIC: never rearrange the initial list.
  * BEST STATIC (offline): the fixed order with the lowest total cost, chosen with hindsight; the transpositions
    needed to reach it from the initial list are counted (Kendall tau distance).
  * OPT (offline): the cheapest possible schedule of rearrangements knowing every request (it may also rearrange
    before the first request, so OPT <= BEST STATIC <= STATIC), computed exactly by
    dynamic programming over all n! list orders (fine for the n = 5 payees here; the general problem is NP-hard).
CLRS proves MOVE-TO-FRONT is 4-competitive: cost(MTF) <= 4 * cost(OPT) when both start from the same list,
via the potential Phi = 2 * (number of inversions between MTF's list and OPT's list).
"""
from __future__ import annotations

import json
import sys
from itertools import permutations
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple


def move_to_front(initial: Sequence[str], requests: Sequence[str],
                  on_step: Optional[Callable] = None) -> Tuple[int, int, List[List[str]]]:
    """Serve the requests with MOVE-TO-FRONT. Returns (access cost, transpositions, lists after each request).
    on_step(t, x, rank, before, after) is an optional hook (rank is 1-based)."""
    L = list(initial)
    access = swaps = 0
    history = []
    for t, x in enumerate(requests):
        i = L.index(x)                       # CLRS: search the list; cost = position i + 1
        access += i + 1
        before = list(L)
        L.insert(0, L.pop(i))                # CLRS: MOVE-TO-FRONT, i adjacent transpositions
        swaps += i
        history.append(list(L))
        if on_step:
            on_step(t, x, i + 1, before, list(L))
    return access, swaps, history


def static_cost(order: Sequence[str], requests: Sequence[str]) -> int:
    pos = {x: k + 1 for k, x in enumerate(order)}
    return sum(pos[x] for x in requests)


def inversions(a: Sequence[str], b: Sequence[str]) -> int:
    """Kendall tau distance: pairs ordered differently in a and b = adjacent swaps needed to turn a into b."""
    pos = {x: k for k, x in enumerate(b)}
    seq = [pos[x] for x in a]
    return sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j])


def best_static(initial: Sequence[str], requests: Sequence[str]) -> Tuple[int, Tuple[str, ...]]:
    """Cheapest fixed order including the swaps to set it up; ties broken by the earliest permutation."""
    return min(((inversions(initial, p) + static_cost(p, requests), p) for p in permutations(initial)),
               key=lambda c: c[0])


def offline_opt(initial: Sequence[str], requests: Sequence[str]) -> Tuple[int, List[Tuple[str, ...]]]:
    """Exact offline optimum by DP over list orders. Before the first request the list may be rearranged (paying
    the swaps); step t pays the position of requests[t] in the current list, then may rearrange to any order at a
    cost of the inversions between the two orders.
    Returns (cost, lists) for one optimal schedule: lists[0] is the list after set-up, lists[t + 1] the list
    after request t has been served and the list rearranged."""
    perms = list(permutations(initial))
    index = {p: k for k, p in enumerate(perms)}
    dist = [[inversions(p, q) for q in perms] for p in perms]
    INF = float("inf")
    start = index[tuple(initial)]
    cost = [float(dist[start][b]) for b in range(len(perms))]    # optional set-up swaps before the first request
    parents: List[List[int]] = []
    for x in requests:
        access = [c + p.index(x) + 1 for c, p in zip(cost, perms)]
        new, par = [INF] * len(perms), [-1] * len(perms)
        for a, ca in enumerate(access):
            if ca == INF:
                continue
            row = dist[a]
            for b in range(len(perms)):
                v = ca + row[b]
                if v < new[b]:
                    new[b], par[b] = v, a
        cost = new
        parents.append(par)
    if not requests:
        return 0, [tuple(initial)]
    end = min(range(len(perms)), key=lambda b: cost[b])
    path, b = [], end
    for par in reversed(parents):
        path.append(perms[b])
        b = par[b]
    path.append(perms[b])                                    # the list after the optional set-up swaps
    return int(cost[end]), path[::-1]


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def main(path: Optional[str] = None) -> None:
    d = load(path or Path(__file__).resolve().parents[1] / "data" / "payees.json")
    L0, req = d["initial_list"], d["requests"]
    access, swaps, hist = move_to_front(L0, req)
    mtf = access + swaps
    st = static_cost(L0, req)
    bs, order = best_static(L0, req)
    opt, _ = offline_opt(L0, req)
    print(f"MOVE-TO-FRONT: cost {mtf} (access {access} + transpositions {swaps}); final list {', '.join(hist[-1])}")
    print(f"Static initial list: cost {st}")
    print(f"Best static list ({', '.join(order)}): cost {bs} including {inversions(L0, order)} setup swaps")
    print(f"Offline optimum: cost {opt}; MTF / OPT = {mtf / opt:.3f} (CLRS bound: 4)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
