"""Gale-Shapley algorithm for the stable-marriage problem (CLRS 4th ed., Section 25.2) applied to a
real problem: matching newly graduated doctors (residents) to hospitals, one position per hospital,
in the spirit of the US National Resident Matching Program (which uses an applicant-proposing variant).

GALE-SHAPLEY: start with everyone unmatched. While some proposer p is free and has not yet proposed to
every member of the other side, p proposes to the highest-ranked receiver h it has not proposed to yet.
If h is free, (p, h) become engaged. Otherwise h compares p with its current partner p': h keeps the one it
ranks higher and the other becomes (or stays) free. The algorithm ends with a perfect, stable matching:
no resident and hospital would both rather be with each other than with their assigned partners
(no blocking pair). It makes at most n^2 proposals, so it runs in O(n^2) time.

CLRS states the procedure with one side proposing; here the residents propose. The matching found is
proposer-optimal: every resident gets the best hospital it has in any stable matching (and every hospital
the worst resident it has in any stable matching).

Deterministic order shared with the Java version: free residents wait in a FIFO queue, initially in file
order; a rejected resident goes to the back of the queue. (The final matching does not depend on this order.)
"""
from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

NIL = -1


def gale_shapley(pref_p: List[List[int]], pref_r: List[List[int]], on_step: Optional[Callable] = None):
    """pref_p[p]: receivers in order of p's preference; pref_r[h]: proposers in order of h's preference.
    Returns (partner_of_p, number of proposals). on_step(event, p, h, other) with event in
    "engage" (h was free), "switch" (h drops other for p), "reject" (h keeps other, rejects p)."""
    n = len(pref_p)
    rank = [[0] * n for _ in range(n)]                  # rank[h][p]: position of p in h's list (0 = best)
    for h in range(n):
        for k, p in enumerate(pref_r[h]):
            rank[h][p] = k
    nxt = [0] * n                                       # next index in p's list to propose to
    partner_p, partner_r = [NIL] * n, [NIL] * n
    free = deque(range(n))                              # all proposers start free
    proposals = 0
    while free:                                         # CLRS: while some proposer is free ...
        p = free.popleft()
        h = pref_p[p][nxt[p]]                           # ... it proposes to its best receiver not yet tried
        nxt[p] += 1
        proposals += 1
        cur = partner_r[h]
        if cur == NIL:                                  # h is free: become engaged
            partner_p[p], partner_r[h] = h, p
            if on_step:
                on_step("engage", p, h, NIL)
        elif rank[h][p] < rank[h][cur]:                 # h prefers p: p' becomes free
            partner_p[p], partner_r[h] = h, p
            partner_p[cur] = NIL
            free.append(cur)
            if on_step:
                on_step("switch", p, h, cur)
        else:                                           # h rejects p
            free.append(p)
            if on_step:
                on_step("reject", p, h, cur)
    return partner_p, proposals


def blocking_pairs(pref_p, pref_r, partner_p) -> List[Tuple[int, int]]:
    """All (p, h) that prefer each other to their partners (empty for a stable matching)."""
    n = len(pref_p)
    partner_r = [NIL] * n
    for p, h in enumerate(partner_p):
        partner_r[h] = p
    out = []
    for p in range(n):
        for h in pref_p[p]:
            if h == partner_p[p]:
                break                                   # p prefers its partner to everyone further down
            if pref_r[h].index(p) < pref_r[h].index(partner_r[h]):
                out.append((p, h))
    return out


@dataclass
class Instance:
    residents: List[str]
    hospitals: List[str]
    pref_res: List[List[int]]
    pref_hosp: List[List[int]]


def load(path: Path) -> Instance:
    rows = list(csv.DictReader(open(path, newline="")))
    res = [r["name"] for r in rows if r["side"] == "resident"]
    hos = [r["name"] for r in rows if r["side"] == "hospital"]
    pr = [[hos.index(x) for x in r["ranking"].split()] for r in rows if r["side"] == "resident"]
    ph = [[res.index(x) for x in r["ranking"].split()] for r in rows if r["side"] == "hospital"]
    return Instance(res, hos, pr, ph)


def main() -> None:
    inst = load(Path(__file__).resolve().parents[1] / "data" / "preferences.csv")
    partner, proposals = gale_shapley(inst.pref_res, inst.pref_hosp)
    print("Matching:", ", ".join(f"{inst.residents[p]}->{inst.hospitals[h]}" for p, h in enumerate(partner)))
    choice = [inst.pref_res[p].index(h) + 1 for p, h in enumerate(partner)]
    print(f"Proposals: {proposals}  Resident's choice obtained: {' '.join(map(str, choice))}  "
          f"Blocking pairs: {len(blocking_pairs(inst.pref_res, inst.pref_hosp, partner))}")


if __name__ == "__main__":
    main()
