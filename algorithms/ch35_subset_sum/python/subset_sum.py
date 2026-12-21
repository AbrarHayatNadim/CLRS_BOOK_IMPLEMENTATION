"""EXACT-SUBSET-SUM, TRIM and APPROX-SUBSET-SUM (CLRS 4th ed., Section 35.5) applied to a real
problem: payment reconciliation. A customer pays one lump-sum deposit into the bank account
without a remittance note, and accounts receivable must find which open invoices it settles,
i.e. a subset of invoice amounts whose sum is as large as possible but not above the deposit.

EXACT-SUBSET-SUM(S, n, t): L_0 = <0>; for i = 1..n, L_i = MERGE-LISTS(L_{i-1}, L_{i-1} + x_i)
and remove every element above t; return the largest element of L_n. Exponential in the worst
case (|L_i| can reach 2^i), pseudo-polynomial O(n t) for integer amounts.

TRIM(L, delta): keep an element only if it exceeds the last kept one by a factor more than
(1 + delta); every removed y is represented by a kept z with y / (1 + delta) <= z <= y.
APPROX-SUBSET-SUM(S, n, t, eps): the same loop with L_i = TRIM(L_i, eps / 2n). It is a fully
polynomial-time approximation scheme: the answer z* satisfies y* / z* <= 1 + eps (Theorem 35.8),
hence z* >= (1 - eps) y*, and the time is polynomial in n and 1/eps.

Exact rational arithmetic (Fraction) is used for the (1 + delta) comparisons, so Python and Java
trim identically. Lists also remember which invoices form each sum, to report the match.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

Entry = Tuple[int, Tuple[int, ...]]       # (sum, indices of the invoices used)


def merge_lists(A: Sequence[Entry], B: Sequence[Entry]) -> List[Entry]:
    """CLRS MERGE-LISTS: merge two sorted lists, dropping duplicate sums (the first one is kept)."""
    out: List[Entry] = []
    i = j = 0
    while i < len(A) or j < len(B):
        if j == len(B) or (i < len(A) and A[i][0] <= B[j][0]):
            e = A[i]; i += 1
        else:
            e = B[j]; j += 1
        if not out or out[-1][0] != e[0]:
            out.append(e)
    return out


def trim(L: Sequence[Entry], delta: Fraction) -> List[Entry]:
    """CLRS TRIM(L, delta): L is sorted; keep y_i only if y_i > last * (1 + delta)."""
    if not L:
        return []
    out = [L[0]]                                         # CLRS: L' = <y_1>
    last = L[0][0]
    for e in L[1:]:                                      # CLRS: for i = 2 to m
        if e[0] > last * (1 + delta):                    # y_i > last (1 + delta): y_i is not represented
            out.append(e)
            last = e[0]
    return out


def _subset_sum(S: Sequence[int], t: int, delta: Optional[Fraction], on_step: Optional[Callable]) -> Entry:
    L: List[Entry] = [(0, ())]                           # CLRS: L_0 = <0>
    for i, x in enumerate(S):                            # CLRS: for i = 1 to n
        plus = [(y + x, idx + (i,)) for y, idx in L]     # L_{i-1} + x_i
        merged = merge_lists(L, plus)                    # MERGE-LISTS
        trimmed = trim(merged, delta) if delta is not None else merged
        kept = [e for e in trimmed if e[0] <= t]         # remove every element greater than t
        if on_step:
            on_step(i, L, plus, merged, trimmed, kept)
        L = kept
    return L[-1]                                         # the largest element of L_n


def exact_subset_sum(S: Sequence[int], t: int, on_step: Optional[Callable] = None) -> Entry:
    """CLRS EXACT-SUBSET-SUM: the largest subset sum <= t, with the invoices used."""
    return _subset_sum(S, t, None, on_step)


def approx_subset_sum(S: Sequence[int], t: int, eps: Fraction, on_step: Optional[Callable] = None) -> Entry:
    """CLRS APPROX-SUBSET-SUM with delta = eps / 2n."""
    n = max(len(S), 1)
    return _subset_sum(S, t, Fraction(eps) / (2 * n), on_step)


def brute_force(S: Sequence[int], t: int) -> int:
    """Largest subset sum <= t over all 2^n subsets."""
    best = 0
    for mask in range(1 << len(S)):
        s = sum(S[i] for i in range(len(S)) if mask >> i & 1)
        if best < s <= t:
            best = s
    return best


@dataclass
class Case:
    deposit: int
    eps: Fraction
    ids: List[str]
    items: List[str]
    amounts: List[int]


def load(invoices: Path, deposit: Path) -> Case:
    with open(invoices, newline="") as f:
        inv = list(csv.DictReader(f))
    with open(deposit, newline="") as f:
        dep = next(csv.DictReader(f))
    return Case(int(dep["deposit"]), Fraction(dep["eps"]), [r["invoice"] for r in inv],
                [r["description"] for r in inv], [int(r["amount"]) for r in inv])


def main() -> None:
    d = Path(__file__).resolve().parents[1] / "data"
    c = load(d / "open_invoices.csv", d / "deposit.csv")
    sizes: Dict[str, List[int]] = {"exact": [], "approx": []}
    ex = exact_subset_sum(c.amounts, c.deposit, lambda i, L, p, m, tr, k: sizes["exact"].append(len(k)))
    ap = approx_subset_sum(c.amounts, c.deposit, c.eps, lambda i, L, p, m, tr, k: sizes["approx"].append(len(k)))
    print(f"Deposit RM {c.deposit}, {len(c.amounts)} open invoices, eps = {c.eps}")
    print("Exact: RM", ex[0], "=", " + ".join(c.ids[i] for i in ex[1]), "| list sizes", sizes["exact"])
    print("Approx: RM", ap[0], "=", " + ".join(c.ids[i] for i in ap[1]), "| list sizes", sizes["approx"])
    print(f"Brute force optimum: RM {brute_force(c.amounts, c.deposit)}")
    print(f"Ratio optimum/approx: {ex[0] / ap[0]:.4f} (guarantee <= 1 + eps = {float(1 + c.eps):.2f})")


if __name__ == "__main__":
    main()
