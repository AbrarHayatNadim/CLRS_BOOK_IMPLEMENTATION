"""Animation trace for LCS, driven by the real implementation's hook.
Header row: clauses of version 2 (Y); left column: clauses of version 1 (X);
grid: each cell shows the CLRS arrow b[i][j] and the value c[i][j]."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from lcs import DIAG, UP, diff, lcs_length, load, print_lcs, trace_path  # noqa: E402

X = load(HERE.parent / "data" / "contract_v1.txt")
Y = load(HERE.parent / "data" / "contract_v2.txt")
m, n = len(X), len(Y)
CW, CH, GX, GY = 100, 50, 8, 8
X0, Y0, HY, LX, LW = 172, 150, 92, 44, 116


def cx(j):
    return X0 + j * (CW + GX)


def cy(i):
    return Y0 + i * (CH + GY)


def cell(i, j):
    return f"c{i}_{j}"


s = Scene("Longest common subsequence")
for j, t in enumerate(Y, start=1):
    s.box(f"y{j}", cx(j), HY, t, w=CW, h=46, style="blue")
for i, t in enumerate(X, start=1):
    s.box(f"x{i}", LX, cy(i), t, w=LW, h=CH, style="chosen")
s.label("vy", cx(1) - 14, HY + 28, "v2 →", size=15, anchor="end", weight=700, style="blue")
s.label("vx", LX + LW / 2, cy(0) + 32, "v1 ↓", size=15, anchor="middle", weight=700)
for i in range(m + 1):
    for j in range(n + 1):
        s.box(cell(i, j), cx(j), cy(i), "0" if i == 0 or j == 0 else "", w=CW, h=CH, style="muted")
grid = [cell(i, j) for i in range(m + 1) for j in range(n + 1)]
s.hide(*grid)
s.step(f"Legal sends version 2 of a loan agreement. Which clauses survived, in the same order, and what changed? "
       f"Version 1 has <b>{m} clauses</b> (left), version 2 has <b>{n}</b> (top).",
       phase="Problem", title="Diff two versions of a contract", dur=3.6, still=True)
s.show(*grid)
s.step("c[i, j] = length of the longest common subsequence of the first i clauses of v1 and the first j of v2. "
       "Against an empty prefix the answer is <b>0</b>: row 0 and column 0.",
       phase="Plan", title="LCS-LENGTH: fill c row by row", dur=3.0)

state = {"filled": 0}
DETAIL = {(1, 1), (1, 2), (1, 3)}


def reset():
    for k in range(m + 1):
        s.set(cell(k, 0), style="muted")
    for k in range(n + 1):
        s.set(cell(0, k), style="muted")
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s.el[cell(i, j)]["text"] != "":
                s.set(cell(i, j), style="default")
    for j in range(1, n + 1):
        s.set(f"y{j}", style="blue")
    for i in range(1, m + 1):
        s.set(f"x{i}", style="chosen")


def hook(i, j, c, b):
    state["filled"] += 1
    s.set(cell(i, j), text=f"{b[i][j]} {c[i][j]}")
    s.count(cells=state["filled"], LCS=c[i][j] if (i, j) == (m, n) else max(map(max, c)))
    if (i, j) in DETAIL:
        reset()
        s.set(cell(i, j), style="active")
        s.set(f"x{i}", style="active")
        s.set(f"y{j}", style="active")
        if b[i][j] == DIAG:
            s.set(cell(i - 1, j - 1), style="blue")
            cap = (f"<i>{X[i - 1]}</i> = <i>{Y[j - 1]}</i>: a match extends the LCS of both shorter prefixes, "
                   f"c[{i},{j}] = c[{i - 1},{j - 1}] + 1 = <b>{c[i][j]}</b> {DIAG}.")
        else:
            s.set(cell(i - 1, j), style="blue")
            s.set(cell(i, j - 1), style="blue")
            arrow = "up" if b[i][j] == UP else "left"
            cap = (f"<i>{X[i - 1]}</i> ≠ <i>{Y[j - 1]}</i>: skip one of them and keep the better of "
                   f"c[{i - 1},{j}] = {c[i - 1][j]} (up) and c[{i},{j - 1}] = {c[i][j - 1]} (left): "
                   f"<b>{c[i][j]}</b>, arrow {arrow} {b[i][j]}.")
        s.step(cap, phase=f"Row {i}", title=f"c[{i},{j}]: compare {X[i - 1]} with {Y[j - 1]}", dur=2.8,
               still=(i, j) == (1, 2))
    elif j == n:
        reset()
        s.set(f"x{i}", style="active")
        matches = [jj for jj in range(1, n + 1) if X[i - 1] == Y[jj - 1]]
        for jj in range(1 if i > 1 else 4, n + 1):
            s.set(cell(i, jj), style="chosen" if jj in matches else "default")
        if i == 1:
            cap = (f"The rest of row 1 has no other <i>{X[0]}</i>, so each cell copies its left neighbour "
                   f"({LEFT_ARROW} or {UP}): row 1 ends at <b>{c[i][n]}</b>.")
        elif matches:
            jj = matches[0]
            cap = (f"Row {i}, <i>{X[i - 1]}</i>: it matches v2 clause {jj}, so c[{i},{jj}] = c[{i - 1},{jj - 1}] + 1 = "
                   f"<b>{c[i][jj]}</b> {DIAG}. Every other cell takes the larger of up and left.")
        else:
            cap = f"Row {i}, <i>{X[i - 1]}</i>: no match in v2, so every cell copies the larger of up and left."
        s.step(cap, phase=f"Row {i}", title=f"Row {i}: {X[i - 1]} against all of v2", dur=2.6,
               still=False)


LEFT_ARROW = "←"
c, b = lcs_length(X, Y, on_step=hook)
common = print_lcs(b, X, m, n)
ops = diff(X, Y)
path = trace_path(b, m, n)

# ------------------------------------------------------------------ trace back with PRINT-LCS
reset()
for j in range(1, n + 1):
    s.set(f"y{j}", style="default")
for i in range(1, m + 1):
    s.set(f"x{i}", style="default")
s.count(cells=m * n, LCS=c[m][n])
chunks = [path[:3], path[3:6], path[6:]]
found = []
for k, chunk in enumerate(chunks):
    for (i, j) in chunk:
        if b[i][j] == DIAG:
            s.set(cell(i, j), style="done")
            s.set(f"x{i}", style="done")
            s.set(f"y{j}", style="done")
            found.append(X[i - 1])
        else:
            s.set(cell(i, j), style="blue")
    if k == 0:
        cap = (f"<b>c[{m},{n}] = {c[m][n]}</b>: five clauses survive in order. PRINT-LCS walks back from the corner: "
               f"{DIAG} means a kept clause, {UP} or ← means skip a clause.")
    elif k == 1:
        cap = (f"Following the arrows: kept so far (from the end) <b>{', '.join(reversed(found))}</b>. "
               f"Cells on a straight run are clauses that were added or removed.")
    else:
        cap = (f"The walk reaches row 1. All kept clauses, in order: <b>{', '.join(common)}</b>.")
    s.step(cap, phase="Trace back", title="PRINT-LCS: follow the arrows back", dur=3.0, still=(k == 2))

removed = [t for op, t in ops if op == "-"]
added = [t for op, t in ops if op == "+"]
moved = [t for t in removed if t in added]
for i in range(1, m + 1):
    if s.el[f"x{i}"]["style"] != "done":
        s.set(f"x{i}", style="red")
for j in range(1, n + 1):
    if s.el[f"y{j}"]["style"] != "done":
        s.set(f"y{j}", style="chosen")
s.step(f"The diff: <b>{len(common)} clauses unchanged</b> (green). Removed from v1: <b>{', '.join(removed)}</b>; "
       f"added in v2: <b>{', '.join(added)}</b>." + (f" The moved clause ({', '.join(moved)}) shows up as one removal plus one addition."
                                              if moved else ""),
       phase="Done", title="Clause-level diff of the two versions", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
