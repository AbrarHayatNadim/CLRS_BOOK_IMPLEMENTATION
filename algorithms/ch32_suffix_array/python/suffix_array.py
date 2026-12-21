"""Suffix array and LCP array (CLRS 4th ed., Section 32.5) applied to a real problem:
indexing a short DNA read to find its longest repeated motif (repeats matter for
primer design and genome assembly) and to look motifs up by binary search.

COMPUTE-SUFFIX-ARRAY(T, n) sorts suffixes by prefix doubling: each suffix gets a
pair (left-rank, right-rank) = (rank of its first l characters, rank of the next l);
sorting the pairs and re-ranking with MAKE-RANKS doubles l each round.
COMPUTE-LCP(T, SA, n) then fills lcp[i] = longest common prefix of the suffixes at
SA[i-1] and SA[i] in O(n) total (the Kasai et al. method), reusing l - 1 from the
previous text position.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple


@dataclass
class Stats:
    rounds: int = 0              # prefix-doubling sorts (including the first, on 2 characters)
    lcp_comparisons: int = 0     # character comparisons in COMPUTE-LCP


def make_ranks(substr_rank: List[List[int]], rank: List[int], n: int) -> None:
    """CLRS MAKE-RANKS: equal (left, right) pairs share a rank; ranks start at 1."""
    r = 1
    rank[substr_rank[0][2]] = r
    for i in range(1, n):
        if substr_rank[i][:2] != substr_rank[i - 1][:2]:
            r += 1
        rank[substr_rank[i][2]] = r


def compute_suffix_array(T: str, stats: Optional[Stats] = None, on_step: Optional[Callable] = None) -> List[int]:
    """SA[k] = start index (0-based) of the k-th smallest suffix.
    on_step("pairs", l, substr_rank) before each sort, ("sorted", l, substr_rank) after it,
    ("ranks", l, rank) after MAKE-RANKS. Here l is the prefix length the pairs describe."""
    n = len(T)
    if n == 0:
        return []
    substr_rank = []
    for i in range(n):                                   # CLRS: left-rank = ord(T[i]), right-rank = ord(T[i+1]) or 0
        substr_rank.append([ord(T[i]), ord(T[i + 1]) if i + 1 < n else 0, i])
    if on_step:
        on_step("pairs", 2, substr_rank)
    substr_rank.sort(key=lambda e: (e[0], e[1]))         # CLRS: sort by left-rank, then right-rank
    if stats:
        stats.rounds += 1
    if on_step:
        on_step("sorted", 2, substr_rank)
    rank = [0] * n
    l = 2
    while l < n:                                         # CLRS: while l < n
        make_ranks(substr_rank, rank, n)                 # CLRS: MAKE-RANKS(substr-rank, rank, n)
        if on_step:
            on_step("ranks", l, rank)
        for e in substr_rank:                            # new pair: (rank of first l chars, rank of next l chars)
            e[0] = rank[e[2]]
            j = e[2] + l
            e[1] = rank[j] if j < n else 0
        if on_step:
            on_step("pairs", 2 * l, substr_rank)
        substr_rank.sort(key=lambda e: (e[0], e[1]))
        if stats:
            stats.rounds += 1
        if on_step:
            on_step("sorted", 2 * l, substr_rank)
        l *= 2                                           # CLRS: l = 2l
    return [e[2] for e in substr_rank]                   # CLRS: SA[i] = substr-rank[i].index


def compute_lcp(T: str, SA: List[int], stats: Optional[Stats] = None,
                on_step: Optional[Callable] = None) -> List[int]:
    """lcp[k] = LCP of suffixes SA[k-1] and SA[k]; lcp[0] = 0.
    on_step("lcp", i, j, k, l): suffix i sits at rank k, its predecessor in SA is j, LCP = l."""
    n = len(T)
    rank = [0] * n
    for k in range(n):                                   # CLRS: rank[SA[i]] = i (inverse of SA)
        rank[SA[k]] = k
    lcp = [0] * n
    l = 0
    for i in range(n):                                   # CLRS: for i = 1 to n, in text order
        if rank[i] > 0:
            j = SA[rank[i] - 1]                          # CLRS: j = SA[rank[i] - 1], the previous suffix
            m = max(i, j)
            while m + l < n:                             # CLRS: while T[i+l] == T[j+l], l = l + 1
                if stats:
                    stats.lcp_comparisons += 1
                if T[i + l] != T[j + l]:
                    break
                l += 1
            lcp[rank[i]] = l
            if on_step:
                on_step("lcp", i, j, rank[i], l)
            if l > 0:
                l -= 1                                   # CLRS: l = l - 1 (the next suffix keeps >= l - 1)
        else:
            l = 0                                        # the smallest suffix has no predecessor
    return lcp


def longest_repeat(T: str, SA: List[int], lcp: List[int]) -> Tuple[str, List[int]]:
    """Longest substring occurring at least twice, and all its start positions."""
    if not lcp or max(lcp) == 0:
        return "", []
    k = max(range(len(lcp)), key=lambda r: (lcp[r], -r))
    rep = T[SA[k]:SA[k] + lcp[k]]
    return rep, find_occurrences(T, SA, rep)


def find_occurrences(T: str, SA: List[int], P: str) -> List[int]:
    """All start positions of P, by two binary searches over the sorted suffixes."""
    n, m = len(SA), len(P)
    lo, hi = 0, n
    while lo < hi:                                       # first suffix whose m-prefix >= P
        mid = (lo + hi) // 2
        if T[SA[mid]:SA[mid] + m] < P:
            lo = mid + 1
        else:
            hi = mid
    start, hi = lo, n
    while lo < hi:                                       # first suffix whose m-prefix > P
        mid = (lo + hi) // 2
        if T[SA[mid]:SA[mid] + m] <= P:
            lo = mid + 1
        else:
            hi = mid
    return sorted(SA[start:lo])


def load(path: Path) -> Dict[str, str]:
    cfg = {}
    for line in path.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            k, v = line.split("=", 1)
            cfg[k.strip()] = v.strip()
    return cfg


def main() -> None:
    cfg = load(Path(__file__).resolve().parents[1] / "data" / "dna_read.txt")
    T, motif = cfg["read"], cfg["motif"]
    st = Stats()
    SA = compute_suffix_array(T, st)
    lcp = compute_lcp(T, SA, st)
    rep, pos = longest_repeat(T, SA, lcp)
    print(f"Read {T} (n={len(T)})")
    print(f"SA  = {SA}")
    print(f"LCP = {lcp}")
    print(f"Longest repeated motif: {rep} (length {len(rep)}) at positions {pos}")
    print(f"Motif {motif} occurs at positions {find_occurrences(T, SA, motif)}")
    print(f"Sorting rounds: {st.rounds}  LCP comparisons: {st.lcp_comparisons}")


if __name__ == "__main__":
    main()
