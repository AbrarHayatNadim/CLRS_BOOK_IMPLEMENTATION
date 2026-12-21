"""Rod cutting (CLRS 4th ed., Section 14.1) applied to a real problem:
a steel service centre cuts an 8-metre bar into pieces that sell for the most.

CUT-ROD(p, n)                  plain recursion, exponential time
MEMOIZED-CUT-ROD(p, n)         top-down with a memo table, Theta(n^2)
BOTTOM-UP-CUT-ROD(p, n)        fills r[0..n] in increasing size, Theta(n^2)
EXTENDED-BOTTOM-UP-CUT-ROD     also records s[j], the size of the first piece
PRINT-CUT-ROD-SOLUTION         follows s[] to list the pieces

p[i - 1] is the price of a piece of length i (CLRS p_i is 1-based); r[j] and s[j]
are indexed by rod length, so r[0] = 0 just as in the book.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple


@dataclass
class Counter:
    calls: int = 0      # calls of the recursive procedures
    checks: int = 0     # candidate values p_i + r[j - i] examined


def cut_rod(p: Sequence[int], n: int, cnt: Optional[Counter] = None) -> int:
    """CLRS: CUT-ROD(p, n). Tries every first piece and recurses on the rest: 2^n calls."""
    if cnt:
        cnt.calls += 1
    if n == 0:
        return 0
    q = float("-inf")
    for i in range(1, n + 1):                       # CLRS: for i = 1 to n
        q = max(q, p[i - 1] + cut_rod(p, n - i, cnt))
    return q


def memoized_cut_rod(p: Sequence[int], n: int, cnt: Optional[Counter] = None) -> int:
    """CLRS: MEMOIZED-CUT-ROD(p, n). r[j] = -inf means 'not yet known'."""
    r = [float("-inf")] * (n + 1)

    def aux(j: int) -> int:                         # CLRS: MEMOIZED-CUT-ROD-AUX(p, j, r)
        if cnt:
            cnt.calls += 1
        if r[j] >= 0:
            return r[j]                             # already solved: look it up
        if j == 0:
            q = 0
        else:
            q = float("-inf")
            for i in range(1, j + 1):
                q = max(q, p[i - 1] + aux(j - i))
        r[j] = q
        return q
    return aux(n)


def bottom_up_cut_rod(p: Sequence[int], n: int) -> int:
    """CLRS: BOTTOM-UP-CUT-ROD(p, n). Solve sizes 0, 1, ..., n in order."""
    r = [0] * (n + 1)                               # CLRS: r[0] = 0
    for j in range(1, n + 1):
        q = float("-inf")
        for i in range(1, j + 1):
            q = max(q, p[i - 1] + r[j - i])         # r[j - i] is already final
        r[j] = q
    return r[n]


def extended_bottom_up_cut_rod(p: Sequence[int], n: int, cnt: Optional[Counter] = None,
                               on_step: Optional[Callable] = None) -> Tuple[List[int], List[int]]:
    """CLRS: EXTENDED-BOTTOM-UP-CUT-ROD(p, n). Returns (r, s): s[j] = best first piece for length j.
    on_step(event, j, i, value, r, s) is an optional hook: events 'try' and 'set'."""
    r = [0] * (n + 1)
    s = [0] * (n + 1)
    for j in range(1, n + 1):                       # CLRS: for j = 1 to n
        q = float("-inf")
        for i in range(1, j + 1):                   # CLRS: for i = 1 to j
            v = p[i - 1] + r[j - i]
            if cnt:
                cnt.checks += 1
            if on_step:
                on_step("try", j, i, v, r, s)
            if q < v:                               # strict: the first best i wins ties
                q = v
                s[j] = i                            # best size of the first piece so far
        r[j] = q
        if on_step:
            on_step("set", j, s[j], q, r, s)
    return r, s


def cut_rod_solution(s: Sequence[int], n: int) -> List[int]:
    """CLRS: PRINT-CUT-ROD-SOLUTION(p, n), returning the piece lengths instead of printing them."""
    pieces = []
    while n > 0:
        pieces.append(s[n])                         # cut off the first piece
        n -= s[n]                                   # and solve the rest the same way
    return pieces


def load(path: Path) -> List[int]:
    with open(path, newline="") as f:
        rows = sorted((int(r["length_m"]), int(r["price_rm"])) for r in csv.DictReader(f))
    return [price for _, price in rows]


def main() -> None:
    p = load(Path(__file__).resolve().parents[1] / "data" / "steel_bar_prices.csv")
    n = len(p)
    c = Counter()
    r, s = extended_bottom_up_cut_rod(p, n, c)
    pieces = cut_rod_solution(s, n)
    naive = Counter()
    assert cut_rod(p, n, naive) == r[n] == memoized_cut_rod(p, n) == bottom_up_cut_rod(p, n)
    print(f"Bar length: {n} m")
    print(f"Best revenue: RM {r[n]} (uncut bar: RM {p[n - 1]})")
    print("Cuts: " + " + ".join(f"{x} m" for x in pieces))
    print("r: " + " ".join(map(str, r)))
    print("s: " + " ".join(map(str, s)))
    print(f"CUT-ROD calls: {naive.calls}  Bottom-up candidate checks: {c.checks}")


if __name__ == "__main__":
    main()
