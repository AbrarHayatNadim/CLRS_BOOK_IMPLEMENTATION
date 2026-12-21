"""Stack (CLRS 4th ed., Section 10.1.3) applied to a real problem: checking the
brackets in spreadsheet formulas before they are saved to a finance workbook.

The stack is an array S[1..n] with an index S.top (0-based here: top = number
of items, S[top - 1] is the newest). STACK-EMPTY, PUSH and POP each take O(1).
POP on an empty stack is an underflow error and PUSH on a full one an
overflow error (CLRS checks underflow; overflow is the array bound).

Bracket rule: push every opening bracket; on a closing bracket, the stack must
be non-empty and its top must be the matching opener; at the end it must be empty.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional


class StackUnderflow(Exception):
    pass


class StackOverflow(Exception):
    pass


class Stack:
    """Fixed-capacity array stack, as in CLRS Figure 10.1."""

    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.S: List = [None] * capacity
        self.top = 0                               # CLRS S.top (number of items)

    def stack_empty(self) -> bool:                 # CLRS STACK-EMPTY(S)
        return self.top == 0

    def push(self, x) -> None:                     # CLRS PUSH(S, x)
        if self.top == len(self.S):
            raise StackOverflow("overflow")
        self.S[self.top] = x
        self.top += 1

    def pop(self):                                 # CLRS POP(S)
        if self.stack_empty():
            raise StackUnderflow("underflow")
        self.top -= 1
        x = self.S[self.top]
        self.S[self.top] = None                    # clear the slot (not needed by CLRS, tidier)
        return x

    def peek(self):
        if self.stack_empty():
            raise StackUnderflow("underflow")
        return self.S[self.top - 1]

    def __len__(self) -> int:
        return self.top

    def items(self) -> List:
        """Bottom to top."""
        return self.S[:self.top]


OPEN = {")": "(", "]": "[", "}": "{"}


@dataclass
class Verdict:
    ok: bool
    message: str
    position: int = 0          # 1-based column of the problem (0 when ok)
    max_depth: int = 0


def check_brackets(formula: str, capacity: int = 8, on_step: Optional[Callable] = None) -> Verdict:
    """Check that (), [] and {} are balanced and properly nested.

    on_step(event, pos, ch, stack) is an optional hook; events: push, pop, mismatch,
    underflow, overflow, unclosed, ok. pos is 0-based.
    """
    st = Stack(capacity)
    depth = 0

    def emit(ev, pos, ch):
        if on_step:
            on_step(ev, pos, ch, st)

    for pos, ch in enumerate(formula):
        if ch in "([{":
            try:
                st.push((ch, pos))
            except StackOverflow:
                emit("overflow", pos, ch)
                return Verdict(False, f"nested deeper than {capacity} at column {pos + 1}", pos + 1, depth)
            depth = max(depth, len(st))
            emit("push", pos, ch)
        elif ch in OPEN:
            try:
                opener, at = st.pop()
            except StackUnderflow:
                emit("underflow", pos, ch)
                return Verdict(False, f"'{ch}' at column {pos + 1} has no opening bracket", pos + 1, depth)
            if opener != OPEN[ch]:
                emit("mismatch", pos, ch)
                return Verdict(False, f"'{ch}' at column {pos + 1} closes '{opener}' from column {at + 1}", pos + 1, depth)
            emit("pop", pos, ch)
    if not st.stack_empty():
        opener, at = st.peek()
        emit("unclosed", len(formula), "")
        return Verdict(False, f"'{opener}' at column {at + 1} is never closed", at + 1, depth)
    emit("ok", len(formula), "")
    return Verdict(True, "balanced", 0, depth)


def load(path: Path) -> List[str]:
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]


def main() -> None:
    formulas = load(Path(__file__).resolve().parents[1] / "data" / "formulas.txt")
    good = 0
    for k, f in enumerate(formulas, 1):
        v = check_brackets(f)
        good += v.ok
        print(f"{k}. {f:<30} {'OK' if v.ok else 'ERROR'}: {v.message} (max depth {v.max_depth})")
    print(f"Balanced: {good} of {len(formulas)}")


if __name__ == "__main__":
    main()
