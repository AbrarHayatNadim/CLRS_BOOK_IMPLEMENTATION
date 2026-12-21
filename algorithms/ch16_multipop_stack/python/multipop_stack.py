"""Multipop stack and amortized analysis (CLRS 4th ed., Section 16.1-16.3) applied to a
broker's order-entry desk: new orders are PUSHed, "undo" POPs the most recent order and
"cancel last k" calls MULTIPOP(S, k).

MULTIPOP(S, k): while not STACK-EMPTY(S) and k > 0: POP(S); k = k - 1.
One MULTIPOP can cost up to n, yet any sequence of n operations costs O(n) in total:
- Aggregate method (16.1): each pushed item is popped at most once, so pops <= pushes <= n.
- Accounting method (16.2): charge PUSH 2 (1 pays the push, 1 credit stays on the item),
  POP and MULTIPOP 0 (each pop is paid by the credit of the item it removes).
- Potential method (16.3): Phi(S) = number of items; amortized cost = actual + delta Phi,
  which is again 2, 0, 0.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

AMORTIZED = {"push": 2, "pop": 0, "multipop": 0}     # accounting-method charges


@dataclass
class Record:
    op: str
    arg: object
    actual: int          # actual cost c_i (unit work: one per item pushed or popped)
    amortized: int       # amortized cost c^_i = c_i + Phi(D_i) - Phi(D_{i-1})
    size: int            # Phi(D_i): items on the stack (= credits stored) after the operation
    popped: List[object] = field(default_factory=list)


class MultipopStack:
    def __init__(self, on_step: Optional[Callable] = None):
        self.S: List[object] = []
        self.history: List[Record] = []
        self.on_step = on_step          # optional hook: on_step("op", record)

    # CLRS: STACK-EMPTY(S)
    def stack_empty(self) -> bool:
        return not self.S

    def _log(self, op, arg, actual, popped=()):
        before = len(self.S) - (1 if op == "push" else 0) + len(popped)
        rec = Record(op, arg, actual, actual + len(self.S) - before, len(self.S), list(popped))
        assert rec.amortized == AMORTIZED[op]
        self.history.append(rec)
        if self.on_step:
            self.on_step("op", rec)
        return rec

    def _pop_one(self):
        if self.stack_empty():
            raise IndexError("underflow")
        return self.S.pop()

    # CLRS: PUSH(S, x)
    def push(self, x) -> Record:
        self.S.append(x)
        return self._log("push", x, 1)

    # CLRS: POP(S)
    def pop(self):
        x = self._pop_one()
        self._log("pop", None, 1, [x])
        return x

    # CLRS: MULTIPOP(S, k)
    def multipop(self, k: int) -> List[object]:
        k0, popped = k, []
        while not self.stack_empty() and k > 0:
            popped.append(self._pop_one())
            k -= 1
        self._log("multipop", k0, len(popped), popped)
        return popped

    # ------------------------------------------------------------ analysis
    def total_actual(self) -> int:
        return sum(r.actual for r in self.history)

    def total_amortized(self) -> int:
        return sum(r.amortized for r in self.history)


def run(ops: List[Tuple[str, Optional[str], Optional[int]]], on_step=None) -> MultipopStack:
    st = MultipopStack(on_step)
    for op, order, k in ops:
        if op == "push":
            st.push(order)
        elif op == "pop":
            st.pop()
        elif op == "multipop":
            st.multipop(k)
        else:
            raise ValueError(op)
    return st


def load(path: Path):
    """Rows (op, order label, k) and a dict order -> ticker."""
    ops, ticker = [], {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            ops.append((r["op"], r["order"] or None, int(r["k"]) if r["k"] else None))
            if r["order"]:
                ticker[r["order"]] = r["ticker"]
    return ops, ticker


def main() -> None:
    ops, _ = load(Path(__file__).resolve().parents[1] / "data" / "session_orders.csv")
    st = run(ops)
    n = len(st.history)
    print(f"Operations: {n}  Actual cost: {st.total_actual()}  Amortized cost: {st.total_amortized()}  "
          f"Bound 2n: {2 * n}")
    print(f"Most expensive operation: {max(r.actual for r in st.history)}  Still open: {', '.join(st.S) or 'none'}")


if __name__ == "__main__":
    main()
