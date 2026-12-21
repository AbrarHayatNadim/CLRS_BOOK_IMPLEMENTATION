"""Longest common subsequence (CLRS 4th ed., Section 14.4) applied to a real problem:
diffing two versions of a loan agreement clause by clause, the way `diff` compares lines.

LCS-LENGTH(X, Y, m, n)   c[i][j] = length of an LCS of the prefixes X[:i] and Y[:j];
                         b[i][j] = which neighbour the value came from (diagonal, up, left)
PRINT-LCS(b, X, i, j)    follows b back from c[m][n] to spell out one LCS

The tables have a row 0 and a column 0 for empty prefixes, exactly as in CLRS;
the sequences themselves are 0-based, so X[i - 1] is CLRS x_i.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

DIAG, UP, LEFT = "↖", "↑", "←"


def lcs_length(X: Sequence, Y: Sequence, on_step: Optional[Callable] = None) -> Tuple[List[List[int]], List[List[str]]]:
    """CLRS: LCS-LENGTH(X, Y, m, n). on_step(i, j, c, b) is called after each cell is filled."""
    m, n = len(X), len(Y)
    c = [[0] * (n + 1) for _ in range(m + 1)]       # row 0 and column 0 stay 0: an empty prefix
    b = [[""] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):                       # CLRS: compute table entries in row-major order
        for j in range(1, n + 1):
            if X[i - 1] == Y[j - 1]:                # x_i = y_j: extend the LCS of both shorter prefixes
                c[i][j] = c[i - 1][j - 1] + 1
                b[i][j] = DIAG
            elif c[i - 1][j] >= c[i][j - 1]:        # drop x_i (CLRS breaks ties upwards)
                c[i][j] = c[i - 1][j]
                b[i][j] = UP
            else:                                   # drop y_j
                c[i][j] = c[i][j - 1]
                b[i][j] = LEFT
            if on_step:
                on_step(i, j, c, b)
    return c, b


def print_lcs(b: Sequence[Sequence[str]], X: Sequence, i: int, j: int) -> list:
    """CLRS: PRINT-LCS(b, X, i, j), returning the LCS as a list (iteratively, so long inputs are fine)."""
    out = []
    while i > 0 and j > 0:
        if b[i][j] == DIAG:
            out.append(X[i - 1])
            i, j = i - 1, j - 1
        elif b[i][j] == UP:
            i -= 1
        else:
            j -= 1
    return out[::-1]


def lcs(X: Sequence, Y: Sequence) -> list:
    _, b = lcs_length(X, Y)
    return print_lcs(b, X, len(X), len(Y))


def trace_path(b: Sequence[Sequence[str]], m: int, n: int) -> List[Tuple[int, int]]:
    """Cells visited by PRINT-LCS from (m, n) until a row or column 0 is reached."""
    path, i, j = [], m, n
    while i > 0 and j > 0:
        path.append((i, j))
        if b[i][j] == DIAG:
            i, j = i - 1, j - 1
        elif b[i][j] == UP:
            i -= 1
        else:
            j -= 1
    return path


def diff(X: Sequence[str], Y: Sequence[str]) -> List[Tuple[str, str]]:
    """Edit script from X to Y: ('=', kept), ('-', removed from X), ('+', added in Y), in document order."""
    _, b = lcs_length(X, Y)
    ops, i, j = [], len(X), len(Y)
    while i > 0 or j > 0:
        if i > 0 and j > 0 and b[i][j] == DIAG:
            ops.append(("=", X[i - 1])); i, j = i - 1, j - 1
        elif i > 0 and (j == 0 or b[i][j] == UP):
            ops.append(("-", X[i - 1])); i -= 1
        else:
            ops.append(("+", Y[j - 1])); j -= 1
    return ops[::-1]


def load(path: Path) -> List[str]:
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]


def main() -> None:
    data = Path(__file__).resolve().parents[1] / "data"
    X, Y = load(data / "contract_v1.txt"), load(data / "contract_v2.txt")
    c, b = lcs_length(X, Y)
    common = print_lcs(b, X, len(X), len(Y))
    ops = diff(X, Y)
    print(f"Version 1 clauses: {len(X)}  Version 2 clauses: {len(Y)}")
    print(f"LCS length: {c[len(X)][len(Y)]}")
    print("Unchanged, in order: " + ", ".join(common))
    print("Removed: " + ", ".join(t for op, t in ops if op == "-"))
    print("Added: " + ", ".join(t for op, t in ops if op == "+"))
    print("Diff: " + " ".join(op + t for op, t in ops))
    print(f"Table cells filled: {len(X) * len(Y)}")


if __name__ == "__main__":
    main()
