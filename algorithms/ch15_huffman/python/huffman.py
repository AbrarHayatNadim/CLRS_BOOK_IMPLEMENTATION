"""Huffman codes (CLRS 4th ed., Section 15.3) applied to a real problem:
compressing the status column of a payment gateway's message log.

HUFFMAN(C): put every character in a min-priority queue Q keyed on frequency;
n - 1 times, extract the two least frequent trees x and y, make them the left
and right children of a new node z with z.freq = x.freq + y.freq, and insert z.
The last tree left is an optimal prefix-code tree. O(n lg n) with a binary heap.

Deterministic tie-breaking (so Python and Java build identical codes): every
node gets a sequence number. Leaves are numbered 0..n-1 in input order and
internal nodes n, n+1, ... in the order they are created. The queue orders by
(frequency, sequence number), and the first tree extracted becomes the LEFT
child (bit 0), the second the RIGHT child (bit 1). A single-symbol alphabet
gets the one-bit code "0".
"""
from __future__ import annotations

import csv
import heapq
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple


@dataclass(eq=False)
class Node:
    freq: int
    seq: int
    symbol: Optional[str] = None
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def huffman(C: Sequence[Tuple[str, int]], on_step: Optional[Callable] = None) -> Optional[Node]:
    """CLRS: HUFFMAN(C). C is a list of (symbol, frequency). Returns the root (None if C is empty).
    on_step(event, nodes, queue) is an optional hook: event 'extract' (nodes = [x, y]) or 'insert'
    (nodes = [z]); queue = the trees now in Q, in priority order."""
    n = len(C)
    if n == 0:
        return None
    Q = [(f, k, Node(f, k, sym)) for k, (sym, f) in enumerate(C)]
    heapq.heapify(Q)                                   # CLRS: Q = C (build a min-heap)
    seq = n
    for _ in range(n - 1):                             # CLRS: for i = 1 to n - 1
        x = heapq.heappop(Q)[2]                        # x = EXTRACT-MIN(Q)
        y = heapq.heappop(Q)[2]                        # y = EXTRACT-MIN(Q)
        if on_step:
            on_step("extract", [x, y], [t[2] for t in sorted(Q)])
        z = Node(x.freq + y.freq, seq, None, x, y)     # allocate z; z.left = x; z.right = y
        seq += 1
        heapq.heappush(Q, (z.freq, z.seq, z))          # INSERT(Q, z)
        if on_step:
            on_step("insert", [z], [t[2] for t in sorted(Q)])
    return Q[0][2]                                     # return EXTRACT-MIN(Q): the root


def codes(root: Optional[Node]) -> Dict[str, str]:
    """Code word of each symbol: 0 = go left, 1 = go right."""
    out: Dict[str, str] = {}
    if root is None:
        return out
    if root.symbol is not None:
        return {root.symbol: "0"}
    stack = [(root, "")]
    while stack:
        v, path = stack.pop()
        if v.symbol is not None:
            out[v.symbol] = path
        else:
            stack.append((v.right, path + "1"))
            stack.append((v.left, path + "0"))
    return out


def encode(text: Sequence[str], table: Dict[str, str]) -> str:
    return "".join(table[c] for c in text)


def decode(bits: str, root: Node) -> List[str]:
    if root.symbol is not None:
        return [root.symbol] * len(bits)
    out, v = [], root
    for b in bits:
        v = v.left if b == "0" else v.right
        if v.symbol is not None:
            out.append(v.symbol)
            v = root
    return out


def cost(C: Sequence[Tuple[str, int]], table: Dict[str, str]) -> int:
    """B(T) = sum of c.freq * depth(c): total encoded bits."""
    return sum(f * len(table[s]) for s, f in C)


def fixed_bits(C: Sequence[Tuple[str, int]]) -> int:
    return max(1, math.ceil(math.log2(len(C)))) * sum(f for _, f in C) if C else 0


def load(path: Path) -> List[Tuple[str, str, int]]:
    with open(path, newline="") as fh:
        return [(r["symbol"], r["status"], int(r["count"])) for r in csv.DictReader(fh)]


def main() -> None:
    rows = load(Path(__file__).resolve().parents[1] / "data" / "gateway_status.csv")
    C = [(sym, cnt) for sym, _, cnt in rows]
    table = codes(huffman(C))
    print("Codes:", ", ".join(f"{sym}={table[sym]}" for sym, _ in C))
    b, fx = cost(C, table), fixed_bits(C)
    print(f"Encoded bits: {b}  Fixed-length bits: {fx}  Saved: {100 * (fx - b) / fx:.1f}%")


if __name__ == "__main__":
    main()
