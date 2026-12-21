"""Binary counter INCREMENT and its amortized cost (CLRS 4th ed., Sections 16.1-16.3), applied to
an ATM's transaction counter stored as a k-bit register in flash memory, where every bit write
wears the chip. How many bit writes does one withdrawal cost?

INCREMENT(A, k): i = 0; while i < k and A[i] == 1: A[i] = 0; i = i + 1;  if i < k: A[i] = 1.
One INCREMENT can flip all k bits, but n INCREMENTs from zero flip fewer than 2n bits in total:
- Aggregate (16.1): bit A[i] flips floor(n / 2^i) times, and sum_i n / 2^i < 2n.
- Accounting (16.2): charge 2 per INCREMENT: 1 pays for setting a bit, 1 is left on that bit
  as credit and later pays for resetting it.
- Potential (16.3): Phi = number of 1 bits; amortized cost = actual + delta Phi <= 2.
A[0] is the low-order bit (0-based, as in CLRS).
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Callable, List, Optional


class BinaryCounter:
    def __init__(self, k: int, start: int = 0, on_step: Optional[Callable] = None):
        if k <= 0:
            raise ValueError("k must be positive")
        self.k = k
        self.A: List[int] = [(start >> i) & 1 for i in range(k)]
        self.flips_per_bit = [0] * k
        self.costs: List[int] = []           # actual cost (bits flipped) of each INCREMENT
        self.amortized: List[int] = []       # actual + change in Phi
        self.on_step = on_step               # on_step(event, i): "reset", "set", "done"

    def value(self) -> int:
        return sum(b << i for i, b in enumerate(self.A))

    def ones(self) -> int:                   # potential Phi(D) = number of 1 bits = credits stored
        return sum(self.A)

    # CLRS: INCREMENT(A, k)
    def increment(self) -> int:
        phi_before, cost, i = self.ones(), 0, 0
        while i < self.k and self.A[i] == 1:   # trailing 1s reset to 0 (the carry ripples left)
            self.A[i] = 0
            self.flips_per_bit[i] += 1
            cost += 1
            if self.on_step:
                self.on_step("reset", i)
            i += 1
        if i < self.k:                         # else: overflow, the counter wraps to 0
            self.A[i] = 1
            self.flips_per_bit[i] += 1
            cost += 1
            if self.on_step:
                self.on_step("set", i)
        self.costs.append(cost)
        self.amortized.append(cost + self.ones() - phi_before)
        if self.on_step:
            self.on_step("done", cost)
        return cost

    def bits(self) -> str:                     # high-order bit first, as written on paper
        return "".join(str(b) for b in reversed(self.A))


def load(path: Path):
    with open(path, newline="") as f:
        return [(r["txn"], int(r["amount_rm"])) for r in csv.DictReader(f)]


K = 6


def main() -> None:
    txns = load(Path(__file__).resolve().parents[1] / "data" / "atm_withdrawals.csv")
    c = BinaryCounter(K)
    for _ in txns:
        c.increment()
    n = len(txns)
    print(f"Increments: {n}  Bit flips: {sum(c.costs)}  Bound 2n: {2 * n}  Max single: {max(c.costs)}")
    print(f"Counter: {c.bits()} = {c.value()}  Flips per bit A[0..{K - 1}]: {c.flips_per_bit}")


if __name__ == "__main__":
    main()
