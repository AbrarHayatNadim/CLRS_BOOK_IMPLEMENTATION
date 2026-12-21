"""Radix sort (CLRS 4th ed., Section 8.3) applied to a real problem: a clearing
centre bundles a batch of deposited cheques by the 3-digit branch code of the
paying branch, so each branch's cheques travel together. Codes have a fixed
number of digits, so radix sort orders them in Θ(d(n + b)) time.

RADIX-SORT(A, n, d): for i = 1 to d, use a stable sort to sort A on digit i
(digit 1 is the least significant). The stable sort here is counting sort on
one decimal digit (b = 10 possible values).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, TypeVar

T = TypeVar("T")


def digit(x: int, i: int, base: int = 10) -> int:
    """Digit i of x, counting from 0 = least significant."""
    return (x // base ** i) % base


def counting_sort_by_digit(A: List[T], i: int, key: Callable[[T], int], base: int = 10) -> List[T]:
    """Stable COUNTING-SORT of A on digit i of key(x) (CLRS Section 8.2)."""
    C = [0] * base
    for x in A:
        C[digit(key(x), i, base)] += 1
    for v in range(1, base):
        C[v] += C[v - 1]
    B: List[Optional[T]] = [None] * len(A)
    for x in reversed(A):                            # back to front keeps it stable
        dv = digit(key(x), i, base)
        B[C[dv] - 1] = x
        C[dv] -= 1
    return B  # type: ignore[return-value]


def radix_sort(A: List[T], d: int, key: Callable[[T], int] = lambda x: x, base: int = 10,
               on_step: Optional[Callable] = None) -> List[T]:
    """CLRS: RADIX-SORT(A, n, d). Keys are non-negative integers with at most d digits.
    on_step(i, A_after_pass) is an optional hook called after each digit pass."""
    for x in A:
        if not 0 <= key(x) < base ** d:
            raise ValueError(f"key {key(x)} has more than {d} digits")
    for i in range(d):                               # CLRS: for i = 1 to d (least significant first)
        A = counting_sort_by_digit(A, i, key, base)
        if on_step:
            on_step(i, list(A))
    return A


@dataclass(frozen=True)
class Cheque:
    cheque_id: str
    branch: int


def load(path: Path) -> List[Cheque]:
    with open(path, newline="") as f:
        return [Cheque(r["cheque"], int(r["branch_code"])) for r in csv.DictReader(f)]


DIGITS = 3


def main() -> None:
    cheques = load(Path(__file__).resolve().parents[1] / "data" / "cheques.csv")
    passes = []
    out = radix_sort(cheques, DIGITS, key=lambda c: c.branch, on_step=lambda i, a: passes.append(a))
    for i, a in enumerate(passes):
        print(f"After pass {i + 1}:", " ".join(f"{c.branch:03d}" for c in a))
    print("Bundles:", ", ".join(f"{c.branch:03d} {c.cheque_id}" for c in out))
    print(f"Passes: {DIGITS}  Digit operations d(n + b) = {DIGITS * (len(cheques) + 10)}")


if __name__ == "__main__":
    main()
