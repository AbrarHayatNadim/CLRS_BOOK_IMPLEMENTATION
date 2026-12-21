"""Offline caching (CLRS 4th ed., Section 15.4) applied to a real problem:
measuring the best possible hit rate of a bank API's FX-rate cache from a
recorded request trace, as a benchmark for the LRU policy it actually runs.

A cache holds k blocks and starts empty. Requests b_1..b_n arrive in order; a
request for a block not in the cache is a miss and the block must be brought
in, evicting another block if the cache is full. With the whole sequence known
in advance (offline), the greedy rule FURTHEST-IN-FUTURE evicts the block whose
next request lies furthest in the future (a block never requested again counts
as infinitely far). CLRS Theorem 15.5: it minimises the number of misses.

The cache is modelled as k numbered slots; a new block takes the evicted
block's slot (or the first empty slot). Ties between blocks never requested
again are broken by the lowest slot number. LRU (least recently used) is
included for comparison; it needs no knowledge of the future.
Running time O(nk) after an O(n) backward pass that finds each next request.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Sequence

INF = float("inf")


@dataclass
class Result:
    misses: int = 0
    hits: int = 0
    outcome: List[str] = field(default_factory=list)   # "hit" / "miss" per request
    evicted: List[Optional[str]] = field(default_factory=list)


def next_use_table(req: Sequence[str]) -> List[float]:
    """nxt[i] = index of the next request for req[i] after position i (INF if none). One backward pass."""
    nxt, last = [INF] * len(req), {}
    for i in range(len(req) - 1, -1, -1):
        nxt[i] = last.get(req[i], INF)
        last[req[i]] = i
    return nxt


def _simulate(req: Sequence[str], k: int, choose: Callable, on_step: Optional[Callable]) -> Result:
    if k < 1:
        raise ValueError("cache size must be at least 1")
    slots: List[Optional[str]] = [None] * k
    res = Result()
    for i, b in enumerate(req):
        if b in slots:                                      # cache hit
            res.hits += 1
            res.outcome.append("hit")
            res.evicted.append(None)
            j, victim = slots.index(b), None
            event = "hit"
        else:                                               # cache miss
            res.misses += 1
            res.outcome.append("miss")
            if None in slots:                               # cache not full: just bring b in
                j, victim, event = slots.index(None), None, "fill"
            else:
                j = choose(i, slots)
                victim, event = slots[j], "evict"
            res.evicted.append(victim)
            slots[j] = b
        if on_step:
            on_step(event, i, j, victim, list(slots))
    return res


def furthest_in_future(req: Sequence[str], k: int, on_step: Optional[Callable] = None) -> Result:
    """Belady's optimal offline policy (CLRS 15.4). on_step(event, i, slot, victim, slots) is an optional
    hook: event 'hit', 'fill' (miss into an empty slot) or 'evict' (miss that evicts victim)."""
    nxt = next_use_table(req)
    next_req = {}                                           # block -> its next request index, kept current

    def choose(i, slots):
        # CLRS: evict the block in the cache whose next access is furthest in the future
        best, best_j = -1, None
        for j, blk in enumerate(slots):
            t = next_req.get(blk, INF)
            if t > best:                                    # strict: ties keep the lowest slot
                best, best_j = t, j
        return best_j

    def hook(event, i, j, victim, slots):
        next_req[req[i]] = nxt[i]
        if on_step:
            on_step(event, i, j, victim, slots)

    return _simulate(req, k, choose, hook)


def lru(req: Sequence[str], k: int, on_step: Optional[Callable] = None) -> Result:
    """Least recently used: evict the block whose last request is oldest (online, no future knowledge)."""
    last = {}

    def choose(i, slots):
        return min(range(len(slots)), key=lambda j: last[slots[j]])

    def hook(event, i, j, victim, slots):
        last[req[i]] = i
        if on_step:
            on_step(event, i, j, victim, slots)

    return _simulate(req, k, choose, hook)


def load(path: Path) -> List[str]:
    with open(path, newline="") as fh:
        return [r["table"] for r in csv.DictReader(fh)]


CACHE_SLOTS = 3


def main() -> None:
    req = load(Path(__file__).resolve().parents[1] / "data" / "fx_requests.csv")
    n = len(req)
    for name, res in (("Furthest-in-future", furthest_in_future(req, CACHE_SLOTS)), ("LRU", lru(req, CACHE_SLOTS))):
        print(f"{name}: misses {res.misses}, hits {res.hits} of {n} requests (hit rate {100 * res.hits / n:.1f}%)")


if __name__ == "__main__":
    main()
