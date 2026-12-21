"""Animation trace for LUP decomposition and LUP-SOLVE, driven by the real implementation's hooks.
Left: the payoff matrix A (rows = scenarios, columns = assets), factored in place into L and U.
Right: the note's payoff b, then y (forward substitution) and x (back substitution)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from lup_decomposition import load, lup_decomposition, lup_solve, split_lu  # noqa: E402

scen, assets, A0, notes, prices = load(HERE.parent / "data" / "note_payoffs.csv")
n = len(A0)
CW, CH, GAP, Y0, X0 = 100, 58, 8, 170, 230
BX, YX, XX = 700, 850, 1000


def cx(j):
    return X0 + j * (CW + GAP)


def cy(i):
    return Y0 + i * (CH + GAP)


def f(v):
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v))).replace("-", "−")
    return f"{v:.3f}".rstrip("0").rstrip(".").replace("-", "−")


def money(v):
    return f"{v:.4f}".replace("-", "−")


events = []


def hook(ev, info):
    events.append((ev, dict(info, A=[r[:] for r in info["A"]], pi=info["pi"][:])))


a = [r[:] for r in A0]
pi = lup_decomposition(a, on_step=hook)
L, U = split_lu(a)
b = notes["NOTE_PROTECT"]
solve_ev = []
x = lup_solve(L, U, pi, b, on_step=lambda *e: solve_ev.append(e))

s = Scene("LUP decomposition")
s.label("tA", X0, Y0 - 58, "Payoff A: RM paid per unit held", size=16, weight=700)
for j, nm in enumerate(assets):
    s.label(f"h{j}", cx(j) + CW / 2, Y0 - 14, nm, size=13, weight=700, anchor="middle", style="muted")
for r in range(n):
    s.label(f"rl{r}", X0 - 14, cy(r) + CH / 2 + 5, scen[r], size=14, weight=700, anchor="end", style="muted")
    for j in range(n):
        s.box(f"a{r}_{j}", cx(j), cy(r), f(A0[r][j]), w=CW, h=CH)
    s.box(f"b{r}", BX, cy(r), f(b[r]), w=96, h=CH, style="blue")
s.label("tb", BX + 48, Y0 - 14, "note pays b", size=13, weight=700, anchor="middle", style="blue")
s.label("eq", BX - 23, cy(1) + CH + 10, "=", size=28, weight=700, anchor="middle")
s.label("formula", 640, 500, "find holdings x with  A x = b", size=18, anchor="middle", style="blue")
s.label("lg", 60, 556, "Prices today: EQUITY 100 · BOND 100 · GOLD 100 · PUT100 3 (RM per unit; illustrative)", size=13,
        style="muted")
s.count(swaps=0)
s.step("A bank sells a <b>capital-protected note</b>: it pays RM 100 in a crash or slowdown and shares in the upside. "
       "Which mix of 4 traded assets pays exactly the same in all 4 scenarios?",
       phase="Problem", title="Replicate a structured note", dur=3.8, still=True)

s.set("formula", text="factor once: P A = L U    then per note:  L y = P b,  U x = y")
s.step("Holdings x must solve <b>A x = b</b>. LUP factors A once in Θ(n³); after that every new note costs only "
       "two Θ(n²) triangular solves.", phase="Plan", title="Factor once, solve many", dur=3.4)

pos = list(range(n))           # pos[i] = original row now in slot i
swaps = 0


def place_rows():
    for i, r in enumerate(pos):
        s.set(f"rl{r}", y=cy(i) + CH / 2 + 5)
        s.set(f"b{r}", y=cy(i))
        for j in range(n):
            s.set(f"a{r}_{j}", y=cy(i))


def paint(A, k_done):
    """Style cells: multipliers of finished columns blue (L), finished U rows green, the rest default."""
    for i, r in enumerate(pos):
        for j in range(n):
            s.set(f"a{r}_{j}", text=f(A[i][j]))
            if j < min(i, k_done):
                st = "blue"
            elif i < k_done:
                st = "done"
            else:
                st = "default"
            s.set(f"a{r}_{j}", style=st)


elim_shown = 0
for ev, info in events:
    k, A = info["k"], info["A"]
    if ev == "pivot":
        paint(A, k)
        if k == n - 1:
            continue
        for i in range(k, n):
            s.set(f"a{pos[i]}_{k}", style="active")
        best = info["row"]
        s.set(f"a{pos[best]}_{k}", style="chosen")
        s.pointer("pv", f"a{pos[best]}_{k}", "pivot", side="top")
        s.set("formula", text=f"column {k + 1}: pick the largest |a| on or below the diagonal = {f(abs(A[best][k]))}")
        s.count(swaps=swaps)
        if k == 0:
            msg = (f"Partial pivoting: of 70, 95, 110 and 130 take the largest, <b>130</b> (<i>{scen[pos[best]]}</i>). "
                   "Dividing by the biggest pivot keeps every multiplier at most 1, so rounding errors stay small.")
        elif best != k:
            msg = (f"Column {k + 1}: the largest remaining entry is <b>{f(A[best][k])}</b> in <i>{scen[pos[best]]}</i>, "
                   f"so that row moves up as the next pivot row.")
        else:
            msg = f"Column {k + 1}: |{f(A[k][k])}| is already the largest remaining entry; no exchange needed."
        s.step(msg, phase=f"Column {k + 1}", title="Choose the pivot", dur=3.2 if k == 0 else 2.6)
        if best == k:
            s.remove("pv")
    elif ev == "swap":
        r = info["row"]
        pos[k], pos[r] = pos[r], pos[k]
        swaps += 1
        place_rows()
        s.count(swaps=swaps)
        s.set("formula", text="π = [" + ", ".join(scen[p] for p in info["pi"]) + "]")
        s.step(f"Exchange rows {k + 1} and {r + 1} (and record it in π). Rows are just equations, so swapping them "
               f"never changes the answer x.", phase=f"Column {k + 1}", title="Exchange rows", dur=2.6)
        s.remove("pv")
    elif ev == "eliminate":
        i = info["i"]
        paint(A, k)
        for j in range(k, n):
            s.set(f"a{pos[k]}_{j}", style="active")
        s.set(f"a{pos[i]}_{k}", style="blue")
        for j in range(k + 1, n):
            s.set(f"a{pos[i]}_{j}", style="chosen")
        s.count(swaps=swaps)
        if k == 0 and elim_shown < 2:
            elim_shown += 1
            s.set("formula", text=f"l = {f(A0[pos[i]][0])} / 130 = {f(A[i][0])};   row −= l × pivot row")
            s.step(f"Row <i>{scen[pos[i]]}</i>: multiplier l = <b>{f(A[i][0])}</b> is stored where the zero would go "
                   f"(it becomes part of L). Subtract l × the pivot row from the rest of the row.",
                   phase="Eliminate", title="Eliminate below the pivot", dur=3.4, still=(elim_shown == 1))
    elif ev == "column":
        paint(A, k + 1)
        s.count(swaps=swaps)
        if k == 0:
            s.set("formula", text="green = row of U    blue = multipliers in L    white = Schur complement left to factor")
            s.step("Column 1 is finished. What is left in white is the <b>Schur complement</b>: a 3 × 3 problem that "
                   "LUP now factors the same way.", phase="Column 1", title="Recurse on the Schur complement", dur=3.2)
        elif k < n - 1:
            s.set("formula", text=f"column {k + 1} done: {n - k - 1} × {n - k - 1} Schur complement left")
            s.step(f"Column {k + 1}: subtract multiples of the pivot row below it. The remaining block shrinks to "
                   f"{n - k - 1} × {n - k - 1}.", phase=f"Column {k + 1}", title="Eliminate below the pivot", dur=2.4)

paint(a, n)
for i in range(n):
    s.set(f"a{pos[i]}_{i}", style="done")
s.set("formula", text="P A = L U:  L = 1 on the diagonal + blue multipliers,  U = green (diagonal "
      + ", ".join(f(U[i][i]) for i in range(n)) + ")")
s.count(swaps=swaps)
s.step(f"Factored in place: one array holds both <b>L</b> (blue, unit diagonal implied) and <b>U</b> (green). "
       f"{swaps} row exchanges, all multipliers ≤ 1.", phase="Factored", title="P A = L U", dur=3.6, still=True)

# ---- LUP-SOLVE for the protected note
s.label("ty", YX + 50, Y0 - 14, "y", size=14, weight=700, anchor="middle", style="active")
s.label("tx", XX + 60, Y0 - 14, "holdings x", size=14, weight=700, anchor="middle", style="done")
for i in range(n):
    s.box(f"y{i}", YX, cy(i), "", w=100, h=CH, style="muted")
    s.box(f"x{i}", XX, cy(i), "", sub=assets[i], w=120, h=CH, style="muted")
s.set("formula", text="forward: y_i = b_π[i] − Σ_{j<i} l_ij y_j")
s.step("Now solve for the note. <b>Forward substitution</b> walks down L: each y uses the permuted payoff and the "
       "y values already found.", phase="Solve", title="LUP-SOLVE: forward, then back", dur=3.0)
for ev, i, v in solve_ev:
    if ev == "forward":
        s.set(f"y{i}", text=f(v) if abs(v) < 1000 else f"{v:.1f}", style="chosen")
        s.set(f"b{pos[i]}", style="active")
        for j in range(i):
            s.set(f"a{pos[i]}_{j}", style="active")
        s.step(f"y{i + 1} = {f(b[pos[i]])} (<i>{scen[pos[i]]}</i> payoff) minus multipliers × earlier y's = <b>{f(v)}</b>.",
               phase="Forward", dur=1.6)
        s.set(f"y{i}", style="blue")
        s.set(f"b{pos[i]}", style="blue")
        for j in range(i):
            s.set(f"a{pos[i]}_{j}", style="blue")
        if i == n - 1:
            s.set("formula", text="back: x_i = (y_i − Σ_{j>i} u_ij x_j) / u_ii")
    else:
        s.set(f"x{i}", text=money(v), style="chosen")
        for j in range(i, n):
            s.set(f"a{pos[i]}_{j}", style="active")
        why = {3: "last row of U has one unknown: the put option.",
               2: "gold's holding comes out as zero: the note does not need gold.",
               1: "the bond supplies the guaranteed floor.",
               0: "half a unit of equity gives the upside."}[i]
        s.step(f"Back substitution up U: {assets[i]} = <b>{money(v)}</b>; {why}", phase="Back", dur=2.0,
               still=(i == 0))
        s.set(f"x{i}", style="done")
        for j in range(i, n):
            s.set(f"a{pos[i]}_{j}", style="done")

price = 0.0
for p, v in zip(prices, x):
    price += p * v
s.set("formula", text=f"cost today = 100×{money(x[0])} + 100×{money(x[1])} + 100×{money(x[2])} + 3×{money(x[3])} "
      f"= RM {price:.2f}")
s.step(f"The portfolio pays exactly what the note pays in every scenario, so the note's fair price is the "
       f"portfolio's cost: <b>RM {price:.2f}</b> per RM 100 note.", phase="Price", title="No-arbitrage price", dur=3.4)

b2 = notes["NOTE_BEAR"]
x2 = lup_solve(L, U, pi, b2)
price2 = sum(p * v for p, v in zip(prices, x2))
for i in range(n):
    s.set(f"b{pos[i]}", text=f(b2[pos[i]]), style="chosen")
    s.set(f"x{i}", text=money(x2[i]), style="done")
    s.hide(f"y{i}")
s.hide("ty")
s.set("tb", text="bear note b")
s.set("formula", text=f"bear note: same L, U, π reused → holdings above, price RM {price2:.2f}  (negative = short)")
s.step(f"A second note (pays more when markets fall) reuses the <b>same factorisation</b>: only Θ(n²) work. "
       f"It needs short equity and gold, and costs <b>RM {price2:.2f}</b>.",
       phase="Done", title="Factor once, solve many", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
