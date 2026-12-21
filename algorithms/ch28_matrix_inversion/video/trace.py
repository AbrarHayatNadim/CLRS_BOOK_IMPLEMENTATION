"""Animation trace for matrix inversion via LUP, driven by the real implementation's hook.
Left: the covariance matrix S (then its packed LUP factors). Right: X, which starts as the identity I and is
replaced column by column by the solutions of S x = e_j. Far right: row sums -> minimum-variance weights."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from matrix_inversion import invert, load, min_variance_weights  # noqa: E402

names, S = load(HERE.parent / "data" / "covariance.csv")
n = len(S)
events = []
inv = invert(S, on_step=lambda ev, info: events.append((ev, info)))
w, vol = min_variance_weights(inv)

CW, CH, GAP, Y0 = 96, 58, 8, 175
SX, IX, ICW, RX = 140, 610, 112, 1110


def sx(j):
    return SX + j * (CW + GAP)


def ix(j):
    return IX + j * (ICW + GAP)


def cy(i):
    return Y0 + i * (CH + GAP)


def g(v, d=4):
    return f"{v:.{d}f}".replace("-", "−")


s = Scene("Matrix inversion via LUP")
s.label("tS", SX, Y0 - 58, "Covariance S of yearly returns", size=16, weight=700)
s.label("tI", IX, Y0 - 58, "S⁻¹ (starts as I)", size=16, weight=700, style="blue")
for j, nm in enumerate(names):
    s.label(f"hs{j}", sx(j) + CW / 2, Y0 - 14, nm, size=13, weight=700, anchor="middle", style="muted")
    s.label(f"hi{j}", ix(j) + ICW / 2, Y0 - 14, nm, size=13, weight=700, anchor="middle", style="muted")
for i, nm in enumerate(names):
    s.label(f"r{i}", SX - 12, cy(i) + CH / 2 + 5, nm, size=13, weight=700, anchor="end", style="muted")
    for j in range(n):
        s.box(f"s{i}_{j}", sx(j), cy(i), g(S[i][j]), w=CW, h=CH, style="blue" if i == j else None)
s.label("note", 640, 500, "diagonal = variance (EQUITY 0.0256 = 16% volatility);  off-diagonal = co-movement",
        size=17, anchor="middle", style="blue")
s.label("lg", 60, 556, "EQUITY: Bursa equity fund · BOND: government bond fund · GOLD · REIT: Malaysian REITs "
        "(illustrative estimates)", size=13, style="muted")
s.hide("tI", *[f"hi{j}" for j in range(n)])
s.count(solves=0)
s.step("An investor holds 4 Malaysian asset classes. Risk is described by the <b>covariance matrix S</b>. "
       "The least risky fully invested mix needs <b>S⁻¹</b>.", phase="Problem", title="Find the lowest-risk portfolio",
       dur=4.2, still=True)

for i in range(n):
    s.set(f"s{i}_{i}", style="default")
    for j in range(n):
        s.box(f"x{i}_{j}", ix(j), cy(i), "1" if i == j else "0", w=ICW, h=CH, style="muted")
s.show("tI", *[f"hi{j}" for j in range(n)])
s.label("times", (sx(n - 1) + CW + IX) / 2, cy(1) + CH + 12, "×", size=30, weight=700, anchor="middle")
s.set("note", text="S X = I  is n separate systems  S x_j = e_j  with the same S")
s.step("The inverse X satisfies <b>S X = I</b>. Read column by column, that is 4 linear systems "
       "S x = e_j that all share the same matrix S.", phase="Plan", title="Inverse = n solves with one matrix", dur=3.8)

for ev, info in events:
    if ev == "factor":
        LU, pi = info["LU"], info["pi"]
        for i in range(n):
            for j in range(n):
                s.set(f"s{i}_{j}", text=g(LU[i][j]), style="blue" if j < i else "done")
        s.set("tS", text="Packed LUP factors of S")
        s.set("note", text="LUP-DECOMPOSITION once: Θ(n³).  π = [" + ", ".join(str(p + 1) for p in pi)
              + "]: no row exchanges needed")
        s.step("Factor S once with <b>LUP-DECOMPOSITION</b>: L (blue multipliers) and U (green) share one array. "
               "This is the only Θ(n³) step.", phase="Factor", title="Factor S = L U once", dur=3.8)
    else:
        j, x = info["j"], info["x"]
        for i in range(n):
            s.set(f"x{i}_{j}", style="active")
        s.count(solves=j)
        if j == 0:
            s.set("note", text="column 1:  solve S x = e₁ = (1, 0, 0, 0)  with LUP-SOLVE, Θ(n²)")
            s.step("Column 1 of I is e₁. Its solution x is column 1 of the inverse: forward substitution with L, then "
                   "back substitution with U.", phase="Column 1", title="Solve one column at a time", dur=3.2)
            y = []
            for i in range(n):                        # forward substitution L y = P e1, shown on its own
                t = 1.0 if pi[i] == 0 else 0.0
                for k in range(i):
                    t -= LU[i][k] * y[k]
                y.append(t)
            for i in range(n):
                s.set(f"x{i}_{j}", text=g(y[i], 3), style="blue")
                for k in range(i):
                    s.set(f"s{i}_{k}", style="active")
            s.set("note", text="forward: y_i = e_π[i] − Σ l_ik y_k   (top to bottom, uses the blue L part)")
            s.step(f"Forward pass down L: y = ({', '.join(g(v, 3) for v in y)}). Each y uses the multipliers "
                   "already stored below the diagonal.", phase="Column 1", dur=3.2)
            for i in range(n):
                for k in range(i):
                    s.set(f"s{i}_{k}", style="blue")
                for k in range(i, n):
                    s.set(f"s{i}_{k}", style="active")
            s.set("note", text="back: x_i = (y_i − Σ u_ik x_k) / u_ii   (bottom to top, uses the green U part)")
        for i in range(n):
            s.set(f"x{i}_{j}", text=g(x[i], 3), style="chosen")
        s.count(solves=j + 1)
        msg = {0: f"Column 1 of S⁻¹ = ({', '.join(g(v, 2) for v in x)}). It reuses the factors: only Θ(n²) work.",
               1: f"Column 2 (e₂): the BOND entry <b>{g(x[1], 1)}</b> is huge because bonds barely move: "
                  f"a precision matrix rewards low risk.",
               2: "Column 3 (e₃): another Θ(n²) solve with the same L and U.",
               3: "Column 4 (e₄): the inverse is complete after n = 4 solves. Total Θ(n³), as cheap as one product."}[j]
        s.set("note", text=f"column {j + 1}:  S x = e{'₁₂₃₄'[j]}")
        s.step(msg, phase=f"Column {j + 1}", dur=3.0 if j else 3.4, still=(j == 0))
        for i in range(n):
            s.set(f"x{i}_{j}", style="done")
            for k in range(n):
                s.set(f"s{i}_{k}", style="blue" if k < i else "done")

s.set("tI", text="S⁻¹", style="done")
s.set("tS", text="Covariance S")
for i in range(n):
    for j in range(n):
        s.set(f"s{i}_{j}", text=g(S[i][j]), style="default")
s.set("note", text="check: S × S⁻¹ = I (to rounding)  and  S⁻¹ is symmetric, like S")
s.step("S⁻¹ is finished and symmetric, as the inverse of a covariance matrix must be. Multiplying back gives the "
       "identity to rounding error.", phase="Inverse", title="The inverse (precision matrix)", dur=3.6, still=True)

s.label("tR", RX + 55, Y0 - 14, "row sum", size=13, weight=700, anchor="middle", style="active")
total = 0.0
for i in range(n):
    rs = sum(inv[i])
    total += rs
    s.box(f"w{i}", RX, cy(i), g(rs, 2), w=110, h=CH, style="active")
    for j in range(n):
        s.set(f"x{i}_{j}", style="blue")
s.set("note", text=f"w = S⁻¹1 / (1ᵀS⁻¹1):  row sums add up to {g(total, 2)}")
s.step("Minimum-variance weights are the <b>row sums of S⁻¹</b>, scaled so they add to 100%.",
       phase="Weights", title="From the inverse to portfolio weights", dur=3.4)

for i in range(n):
    s.set(f"w{i}", text=f"{100 * w[i]:.2f}%", style="done")
    for j in range(n):
        s.set(f"x{i}_{j}", style="done")
s.set("tR", text="weight", style="done")
s.hide("times")
s.set("note", text=f"lowest-risk mix: volatility {100 * vol:.2f}% a year  (equity alone: 16%)")
s.step(f"Lowest-risk portfolio: <b>{100 * w[1]:.2f}% bonds</b>, {100 * w[0]:.2f}% equity, {100 * w[2]:.2f}% gold, "
       f"{100 * w[3]:.2f}% REITs, with <b>{100 * vol:.2f}%</b> yearly volatility.",
       phase="Done", title="Minimum-variance portfolio", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
