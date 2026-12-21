"""Knuth-Morris-Pratt matching (CLRS 4th ed., Section 32.4) applied to a real problem:
a network operations centre polls an uplink once a minute (U = up, D = down) and
raises a "flapping link" alert whenever the status log contains U D U D U.

COMPUTE-PREFIX-FUNCTION(P, m): pi[q] = length of the longest proper prefix of
P[:q] that is also a suffix of it. KMP-MATCHER(T, P, n, m) scans T once; on a
mismatch it falls back to q = pi[q] instead of moving the text pointer back.
Indices are 0-based in code: pi[q] here is CLRS's pi[q] for the prefix of length q.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple


@dataclass
class Stats:
    comparisons: int = 0   # character comparisons P[k] vs T[i] or P[k] vs P[q] (both phases)
    fallbacks: int = 0     # times q = pi[q] was applied during matching


def compute_prefix_function(P: str, stats: Optional[Stats] = None,
                            on_step: Optional[Callable] = None) -> List[int]:
    """pi[q] for q = 1..m (pi[0] unused, kept 0). on_step("pi", q, k) after each entry."""
    m = len(P)
    pi = [0] * (m + 1)
    if m == 0:
        return pi
    pi[1] = 0                                     # CLRS: pi[1] = 0
    k = 0
    for q in range(2, m + 1):                     # CLRS: for q = 2 to m
        while k > 0:                              # CLRS: while k > 0 and P[k+1] != P[q]
            if stats:
                stats.comparisons += 1
            if P[k] == P[q - 1]:
                break
            k = pi[k]                             #   k = pi[k]
        if stats:
            stats.comparisons += 1
        if P[k] == P[q - 1]:                      # CLRS: if P[k+1] == P[q]
            k += 1
        pi[q] = k                                 # CLRS: pi[q] = k
        if on_step:
            on_step("pi", q, k)
    return pi


def kmp_matcher(T: str, P: str, stats: Optional[Stats] = None, on_step: Optional[Callable] = None,
                pi: Optional[List[int]] = None) -> List[int]:
    """Every valid shift (0-based, overlaps included). Events for on_step:
    ("fall", i, q_old, q_new), ("char", i, q, ok) after T[i] is processed, ("match", i, shift)."""
    n, m = len(T), len(P)
    if m == 0:
        return list(range(n + 1))
    if pi is None:
        pi = compute_prefix_function(P, stats)
    q = 0                                         # CLRS: number of characters matched
    shifts: List[int] = []
    for i in range(n):                            # CLRS: for i = 1 to n
        while q > 0:                              # CLRS: while q > 0 and P[q+1] != T[i]
            if stats:
                stats.comparisons += 1
            if P[q] == T[i]:
                break
            if on_step:
                on_step("fall", i, q, pi[q])
            q = pi[q]                             #   next character does not match
            if stats:
                stats.fallbacks += 1
        if stats:
            stats.comparisons += 1
        ok = P[q] == T[i]
        if ok:                                    # CLRS: if P[q+1] == T[i]
            q += 1                                #   next character matches
        if on_step:
            on_step("char", i, q, ok)
        if q == m:                                # CLRS: if q == m, all of P is matched
            shifts.append(i - m + 1)
            if on_step:
                on_step("match", i, i - m + 1)
            q = pi[q]                             #   look for the next match
            if stats:
                stats.fallbacks += 1
    return shifts


def load(folder: Path) -> Tuple[str, List[Tuple[str, str]]]:
    pattern = (folder / "flap_pattern.txt").read_text().strip()
    with open(folder / "link_status.csv", newline="") as f:
        polls = [(r["time"], r["status"]) for r in csv.DictReader(f)]
    return pattern, polls


def main() -> None:
    P, polls = load(Path(__file__).resolve().parents[1] / "data")
    T = "".join(s for _, s in polls)
    st = Stats()
    pi = compute_prefix_function(P, st)
    print(f"Pattern {P}  prefix function pi[1..{len(P)}] = {pi[1:]}")
    shifts = kmp_matcher(T, P, st, pi=pi)
    print(f"Status log {T} (n={len(T)})")
    print(f"Flapping at shifts {shifts}  Alerts at " + ", ".join(polls[s + len(P) - 1][0] for s in shifts))
    print(f"Comparisons: {st.comparisons}  Fallbacks: {st.fallbacks}")


if __name__ == "__main__":
    main()
