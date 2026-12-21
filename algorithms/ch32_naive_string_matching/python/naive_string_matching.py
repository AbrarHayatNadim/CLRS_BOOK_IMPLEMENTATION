"""Naive string matching (CLRS 4th ed., Section 32.1) applied to a real problem:
screening card-transaction descriptions for a scam keyword ("GIFT", as in
gift-card scams) before a payment is released.

NAIVE-STRING-MATCHER(T, P, n, m): for every shift s = 0..n-m, test whether
P[1..m] = T[s+1..s+m] and report s if so. The test compares characters left
to right and stops at the first mismatch, so we can count comparisons.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple


@dataclass
class Stats:
    comparisons: int = 0   # character comparisons T[s+k] vs P[k]


def naive_string_matcher(T: str, P: str, stats: Optional[Stats] = None,
                         on_step: Optional[Callable] = None) -> List[int]:
    """Return every valid shift s (0-based) with T[s:s+m] == P, overlapping ones included.
    on_step("shift", s, k, ok) is called after testing shift s: k = characters matched
    before the first mismatch (k == m when ok)."""
    n, m = len(T), len(P)
    shifts: List[int] = []
    if m == 0:
        return list(range(n + 1))             # the empty pattern occurs at every shift
    for s in range(n - m + 1):                 # CLRS: for s = 0 to n - m
        k = 0                                  # CLRS: if P[1:m] == T[s+1:s+m] (char by char)
        while k < m:
            if stats:
                stats.comparisons += 1
            if T[s + k] != P[k]:
                break
            k += 1
        ok = k == m
        if ok:
            shifts.append(s)                   # CLRS: print "Pattern occurs with shift" s
        if on_step:
            on_step("shift", s, k, ok)
    return shifts


def load(folder: Path) -> Tuple[str, List[Tuple[str, str]]]:
    keyword = (folder / "keyword.txt").read_text().strip()
    with open(folder / "transactions.csv", newline="") as f:
        rows = [(r["txn_id"], r["description"]) for r in csv.DictReader(f)]
    return keyword, rows


def main() -> None:
    keyword, rows = load(Path(__file__).resolve().parents[1] / "data")
    st = Stats()
    flagged = total = 0
    print(f"Keyword: {keyword}")
    for txn, desc in rows:
        shifts = naive_string_matcher(desc, keyword, st)
        total += len(shifts)
        flagged += bool(shifts)
        print(f"{txn} {desc} -> " + (f"FLAG at shifts {shifts}" if shifts else "clear"))
    print(f"Flagged: {flagged} of {len(rows)}  Matches: {total}  Comparisons: {st.comparisons}")


if __name__ == "__main__":
    main()
