"""Activity selection (CLRS 4th ed., Section 15.1) applied to a real problem:
booking the largest number of surgeries into one hospital operating theatre.

Activities a_1..a_n have start s_i and finish f_i and occupy the half-open
interval [s_i, f_i); two are compatible when one finishes no later than the
other starts. CLRS assumes the activities are sorted by finish time; the
greedy choice is "always take the compatible activity that finishes first".

RECURSIVE-ACTIVITY-SELECTOR(s, f, k, n): find the first m > k with s_m >= f_k,
then return {a_m} plus the recursive answer from m. CLRS adds a fictitious
a_0 with f_0 = 0; here k = -1 plays that role (0-based indices).
GREEDY-ACTIVITY-SELECTOR(s, f, n): the same idea as one loop.
Both run in Theta(n) after an O(n lg n) sort by finish time.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence


@dataclass(frozen=True)
class Activity:
    id: str
    name: str
    start: int   # minutes after midnight
    finish: int


def to_min(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hhmm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def sort_by_finish(acts: Sequence[Activity]) -> List[Activity]:
    """CLRS precondition: f_1 <= f_2 <= ... <= f_n. Ties: earlier start, then input order (stable sort)."""
    return sorted(acts, key=lambda a: (a.finish, a.start))


def recursive_activity_selector(s: Sequence[int], f: Sequence[int], k: int, n: int,
                                on_step: Optional[Callable] = None) -> List[int]:
    """CLRS: RECURSIVE-ACTIVITY-SELECTOR(s, f, k, n). Returns 0-based indices; call with k = -1."""
    fk = f[k] if k >= 0 else float("-inf")    # fictitious a_0 finishes before everything
    m = k + 1
    while m < n and s[m] < fk:                 # find the first activity in S_k to finish
        if on_step:
            on_step("reject", m, k)
        m += 1
    if m < n:
        if on_step:
            on_step("select", m, k)
        return [m] + recursive_activity_selector(s, f, m, n, on_step)
    return []


def greedy_activity_selector(s: Sequence[int], f: Sequence[int], n: Optional[int] = None,
                             on_step: Optional[Callable] = None) -> List[int]:
    """CLRS: GREEDY-ACTIVITY-SELECTOR(s, f, n). Returns 0-based indices of the chosen activities.
    on_step(event, m, k) is an optional hook: event 'select' or 'reject', k = last chosen (-1 = none)."""
    n = len(s) if n is None else n
    if n == 0:
        return []
    if on_step:
        on_step("select", 0, -1)
    A = [0]                                    # CLRS: A = {a_1}
    k = 0
    for m in range(1, n):                      # CLRS: for m = 2 to n
        if s[m] >= f[k]:                       # is a_m in S_k?
            A.append(m)
            if on_step:
                on_step("select", m, k)
            k = m                              # a_k is now the most recent addition
        elif on_step:
            on_step("reject", m, k)
    return A


def load(path: Path) -> List[Activity]:
    with open(path, newline="") as fh:
        return [Activity(r["id"], r["procedure"], to_min(r["start"]), to_min(r["finish"]))
                for r in csv.DictReader(fh)]


def solve(acts: Sequence[Activity]) -> List[Activity]:
    srt = sort_by_finish(acts)
    idx = greedy_activity_selector([a.start for a in srt], [a.finish for a in srt])
    return [srt[i] for i in idx]


def main() -> None:
    acts = load(Path(__file__).resolve().parents[1] / "data" / "theatre_requests.csv")
    chosen = solve(acts)
    print("Booked:", ", ".join(f"{a.id} {a.name} {hhmm(a.start)}-{hhmm(a.finish)}" for a in chosen))
    used = sum(a.finish - a.start for a in chosen)
    print(f"Surgeries booked: {len(chosen)} of {len(acts)}  Theatre minutes used: {used}")


if __name__ == "__main__":
    main()
