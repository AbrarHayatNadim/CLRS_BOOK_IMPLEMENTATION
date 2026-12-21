"""Animation trace for standard matrix multiplication, driven by the real implementation's hook.
Holdings H (left) times shocks S (middle) gives the fund x scenario loss table E (right)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from matrix_multiply import Stats, load_matrix, matrix_multiply  # noqa: E402

funds, assets, H = load_matrix(HERE.parent / "data" / "holdings.csv")
_, scen, S = load_matrix(HERE.parent / "data" / "shocks.csv")
n = 4
CW, CH, GAP, Y0 = 72, 50, 6, 200
GX = {"H": 120, "S": 500, "E": 890}
FULL_F = "GRW Growth · INC Income · BAL Balanced · SYR Shariah"
FULL_S = "RATE rates +2% · OIL oil −30% · MYR ringgit −10% · CRASH equities −20%"


def cx(g, j):
    return GX[g] + j * (CW + GAP)


def cy(i):
    return Y0 + i * (CH + GAP)


def mfmt(v):
    return str(v).replace("-", "−")


s = Scene("Standard matrix multiplication")
for g, title, rows, cols, M in (("H", "Holdings H (RM million)", funds, assets, H),
                                ("S", "Shocks S (RM k per RM 1m)", assets, scen, S),
                                ("E", "Loss table E = H × S (RM k)", funds, scen, None)):
    s.label(f"t{g}", GX[g], Y0 - 52, title, size=16, weight=700)
    for j, c in enumerate(cols):
        s.label(f"c{g}{j}", cx(g, j) + CW / 2, Y0 - 12, c, size=13, weight=700, anchor="middle", style="muted")
    if g != "S":
        for i, r in enumerate(rows):
            s.label(f"r{g}{i}", GX[g] - 10, cy(i) + CH / 2 + 5, r, size=13, weight=700, anchor="end", style="muted")
    for i in range(n):
        for j in range(n):
            s.box(f"{g}{i}_{j}", cx(g, j), cy(i), "" if M is None else mfmt(M[i][j]), w=CW, h=CH,
                  style="muted" if M is None else None)
s.label("x", 461, Y0 + 2 * (CH + GAP) + 2, "×", size=30, weight=700, anchor="middle")
s.label("eq", 842, Y0 + 2 * (CH + GAP) + 2, "=", size=30, weight=700, anchor="middle")
s.label("formula", 640, 470, "", size=17, anchor="middle", style="blue")
s.label("lg1", 120, 530, FULL_F, size=13, style="muted")
s.label("lg2", 120, 552, FULL_S, size=13, style="muted")
s.count(multiplications=0)
s.step("Four funds hold four asset classes (RM million). Risk has four stress scenarios, each with a loss per "
       "RM 1 million held. Goal: the <b>loss of every fund in every scenario</b>.",
       phase="Problem", title="Stress-test 4 funds under 4 scenarios", dur=3.6, still=True)

events = []
st = Stats()
matrix_multiply(H, S, st, on_step=lambda *e: events.append(e))


def reset_styles():
    for g in "HS":
        for i in range(n):
            for j in range(n):
                s.set(f"{g}{i}_{j}", style="default")


def light(i, j):
    reset_styles()
    for k in range(n):
        s.set(f"H{i}_{k}", style="blue")
        s.set(f"S{k}_{j}", style="blue")


def term(i, j, k):
    return f"{H[i][k]}×{'(' + mfmt(S[k][j]) + ')' if S[k][j] < 0 else S[k][j]}"


s.set("formula", text="E[f][s] = Σ over assets a of  H[f][a] × S[a][s]")
s.step("Each fund's loss is linear in what it holds: add up <i>amount held × loss per RM 1m</i> over the four asset "
       "classes. That sum is exactly a <b>matrix product</b>.", phase="Plan", title="Losses add up: a matrix product", dur=3.4)

light(0, 0)
s.set("E0_0", style="active", text="0")
s.set("formula", text="E[GRW][RATE] = row GRW of H · column RATE of S")
s.step("One cell at a time: fund <i>GRW</i>'s loss under <i>RATE</i> pairs <b>row GRW of H</b> with "
       "<b>column RATE of S</b>.", phase="Cell (1,1)", title="Each cell is a row times a column", dur=3.0)

mults = 0
done_cells = []
for ev in events:
    if ev[0] == "mult":
        _, i, j, k, part = ev
        mults += 1
        if (i, j) == (0, 0):
            light(0, 0)
            s.set(f"H0_{k}", style="active")
            s.set(f"S{k}_0", style="active")
            s.set("E0_0", text=mfmt(part), style="active")
            s.set("formula", text="E[GRW][RATE] = " + " + ".join(term(0, 0, kk) for kk in range(k + 1))
                  + f" = {mfmt(part)}")
            s.count(multiplications=mults)
            why = {0: f"GRW holds RM {H[0][0]}m of equities; each RM 1m loses {-S[0][0]}k when rates rise.",
                   1: "Add the bond position's loss to the running total c_ij.",
                   2: "REITs are rate-sensitive too: add their loss.",
                   3: f"Last term (energy). After n = 4 products the cell is final: <b>{mfmt(part)}</b> thousand."}[k]
            s.step(f"{term(0, 0, k)} = {mfmt(H[0][k] * S[k][0])}. {why}", phase="Cell (1,1)",
                   dur=2.6 if k < 3 else 3.2, still=(k == 3))
    else:
        _, i, j, val = ev
        done_cells.append((i, j))
        s.set(f"E{i}_{j}", text=mfmt(val), style="done")
        if (i, j) == (0, 1):
            light(0, 1)
            s.set("E0_1", style="chosen")
            s.set("formula", text="E[GRW][OIL] = " + " + ".join(term(0, 1, kk) for kk in range(n)) + f" = {mfmt(val)}")
            s.count(multiplications=mults)
            s.step(f"Next column, same row: oil −30% hits GRW's energy stake hard: <b>{mfmt(val)}</b> thousand. "
                   "Another 4 multiplications.", phase="Cell (1,2)", title="Slide along the row", dur=3.0)
        elif j == n - 1:
            light(i, 0)
            reset_styles()
            for k in range(n):
                s.set(f"H{i}_{k}", style="blue")
            for jj in range(n):
                s.set(f"E{i}_{jj}", style="chosen")
            s.set("formula", text=f"row {funds[i]}: {n} cells × {n} products = {n * n} multiplications")
            s.count(multiplications=mults)
            msg = {0: "The rest of row GRW works the same way. The equity crash is GRW's worst case.",
                   1: "Row INC: the bond-heavy Income fund suffers most when <b>rates rise</b>, not in the crash.",
                   2: "Row BAL: a balanced mix, so its losses sit between Growth and Income.",
                   3: f"Row SYR completes the table: <b>{mults} = 4³</b> scalar multiplications in total."}[i]
            s.step(msg, phase=f"Row {i + 1}", title="Fill the table row by row", dur=3.2, still=(i == 1))
            for jj in range(n):
                s.set(f"E{i}_{jj}", style="done")

reset_styles()
E = [[0] * n for _ in range(n)]
for ev in events:
    if ev[0] == "cell":
        E[ev[1]][ev[2]] = ev[3]
worst = min((E[i][j], i, j) for i in range(n) for j in range(n))
s.set(f"E{worst[1]}_{worst[2]}", style="red")
s.set("formula", text=f"Worst: {funds[worst[1]]} under {scen[worst[2]]} = {mfmt(worst[0])} thousand (RM {-worst[0] / 1000:.2f}m)")
s.count(multiplications=st.multiplications)
s.step(f"Done. Worst case: the <b>Growth fund in an equity crash, RM {-worst[0] / 1000:.2f} million</b>. "
       f"n² cells × n products = <b>Θ(n³)</b>: {st.multiplications} multiplications for n = 4.",
       phase="Done", title="Full loss table", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
