"""Online caching: LRU and RANDOMIZED-MARKING compared with furthest-in-future (CLRS 4th ed., Section 27.3),
applied to a real problem: which pages of a bank's mobile web app should a small CDN edge cache keep?

A cache holds k blocks and starts empty; requests arrive one at a time and a miss must bring the block in,
evicting another if the cache is full. The cache is modelled as k numbered slots: a new block takes the evicted
block's slot or the first empty slot.
  * LRU (online, deterministic): evict the least recently used block. k-competitive: misses <= k * OPT.
  * RANDOMIZED-MARKING (online, randomized): on a hit, mark the block. On a miss with a full cache: if every
    cached block is marked, unmark them all (a new phase starts); evict an unmarked block chosen uniformly at
    random; bring the new block in and mark it. Expected misses <= 2 H_k * OPT, i.e. O(lg k)-competitive.
  * FURTHEST-IN-FUTURE (offline, CLRS 15.4): evict the block whose next request is furthest away; optimal.
Randomness comes from a documented PRNG shared with the Java version:
    x = (6364136223846793005 * x + 1442695040888963407) mod 2^64, draw = x >> 33, choice = draw mod (#unmarked),
counting unmarked slots in slot order.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Callable, List, Optional, Sequence

MASK = (1 << 64) - 1


class Lcg:
    def __init__(self, seed: int):
        self.x = seed & MASK

    def next(self) -> int:
        self.x = (6364136223846793005 * self.x + 1442695040888963407) & MASK
        return self.x >> 33


@dataclass
class Result:
    misses: int = 0
    outcome: List[str] = field(default_factory=list)          # "hit" / "miss" per request
    phases: int = 0                                           # marking only: number of phases


def _check(k: int) -> None:
    if k < 1:
        raise ValueError("cache size must be at least 1")


def lru(req: Sequence[str], k: int, on_step: Optional[Callable] = None) -> Result:
    """LRU. on_step(i, event, slot, victim, slots, extra) with event 'hit', 'fill' or 'evict'; extra = last-use times."""
    _check(k)
    slots: List[Optional[str]] = [None] * k
    last = {}
    res = Result()
    for i, b in enumerate(req):
        victim = None
        if b in slots:
            j, event = slots.index(b), "hit"
        else:
            res.misses += 1
            if None in slots:
                j, event = slots.index(None), "fill"
            else:                                             # CLRS: evict the least recently used block
                j = min(range(k), key=lambda s: last[slots[s]])
                victim, event = slots[j], "evict"
            slots[j] = b
        last[b] = i
        res.outcome.append("hit" if event == "hit" else "miss")
        if on_step:
            on_step(i, event, j, victim, list(slots), {x: last[x] for x in slots if x})
    return res


def randomized_marking(req: Sequence[str], k: int, seed: int, on_step: Optional[Callable] = None) -> Result:
    """CLRS RANDOMIZED-MARKING with the documented LCG. on_step(i, event, slot, victim, slots, marked) where
    event is 'hit', 'fill', 'evict' or 'evict-new-phase' and marked is the list of mark bits after the step."""
    _check(k)
    rng = Lcg(seed)
    slots: List[Optional[str]] = [None] * k
    marked = [False] * k
    res = Result(phases=1 if req else 0)
    for i, b in enumerate(req):
        victim = None
        if b in slots:                                        # hit: mark b
            j, event = slots.index(b), "hit"
        else:
            res.misses += 1
            if None in slots:
                j, event = slots.index(None), "fill"
            else:
                event = "evict"
                if all(marked):                               # every cached block marked: start a new phase
                    marked = [False] * k
                    res.phases += 1
                    event = "evict-new-phase"
                unmarked = [s for s in range(k) if not marked[s]]
                j = unmarked[rng.next() % len(unmarked)]      # uniformly random unmarked block
                victim = slots[j]
            slots[j] = b
        marked[j] = True
        res.outcome.append("hit" if event == "hit" else "miss")
        if on_step:
            on_step(i, event, j, victim, list(slots), list(marked))
    return res


def furthest_in_future(req: Sequence[str], k: int, on_step: Optional[Callable] = None) -> Result:
    """Optimal offline policy; ties (e.g. blocks never requested again) go to the lowest slot."""
    _check(k)
    n = len(req)
    nxt, seen = [n] * n, {}
    for i in range(n - 1, -1, -1):
        nxt[i] = seen.get(req[i], n + 1)                      # n + 1 = never requested again
        seen[req[i]] = i
    slots: List[Optional[str]] = [None] * k
    next_use = {}
    res = Result()
    for i, b in enumerate(req):
        victim = None
        if b in slots:
            j, event = slots.index(b), "hit"
        else:
            res.misses += 1
            if None in slots:
                j, event = slots.index(None), "fill"
            else:
                j = max(range(k), key=lambda s: (next_use[slots[s]], -s))
                victim, event = slots[j], "evict"
            slots[j] = b
        next_use[b] = nxt[i]
        res.outcome.append("hit" if event == "hit" else "miss")
        if on_step:
            on_step(i, event, j, victim, list(slots), dict(next_use))
    return res


def k_phases(req: Sequence[str], k: int) -> int:
    """Number of phases: maximal segments containing at most k distinct blocks."""
    phases, distinct = 0, set()
    for b in req:
        if b not in distinct and len(distinct) == k:
            distinct = set()
        if not distinct:
            phases += 1
        distinct.add(b)
    return phases


def harmonic(k: int) -> Fraction:
    return sum((Fraction(1, i) for i in range(1, k + 1)), Fraction(0))


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def main(path: Optional[str] = None) -> None:
    d = load(path or Path(__file__).resolve().parents[1] / "data" / "cdn_requests.json")
    req, k, seed, trials = d["requests"], d["cache_size"], d["seed"], d["trials"]
    opt = furthest_in_future(req, k).misses
    lr = lru(req, k).misses
    mk = randomized_marking(req, k, seed)
    total = sum(randomized_marking(req, k, s).misses for s in range(1, trials + 1))
    bound = 2 * harmonic(k)
    print(f"{len(req)} requests, cache of {k} pages, {k_phases(req, k)} phases")
    print(f"Furthest-in-future (offline optimum): {opt} misses")
    print(f"LRU: {lr} misses, ratio {lr / opt:.3f} (guarantee k = {k})")
    print(f"RANDOMIZED-MARKING, seed {seed}: {mk.misses} misses in {mk.phases} phases, ratio {mk.misses / opt:.3f}")
    print(f"RANDOMIZED-MARKING, mean over seeds 1..{trials}: {total / trials:.3f} misses, ratio {total / trials / opt:.3f} "
          f"(guarantee 2H_k = {float(bound):.3f})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
