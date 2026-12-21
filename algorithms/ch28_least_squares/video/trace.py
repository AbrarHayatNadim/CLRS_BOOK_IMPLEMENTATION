"""Animation trace for least-squares approximation, driven by the real implementation's hook.
Left: yields vs maturity on a small chart (points = nodes, curves = chains of short edges).
Right: the design matrix A, then the normal equations (A^T A) c = A^T y and the solution c."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from least_squares import evaluate, least_squares, load, sse  # noqa: E402

ts, ys = load(HERE.parent / "data" / "mgs_yields.csv")
m = len(ts)
events = []
quad = least_squares(ts, ys, 2, on_step=lambda ev, info: events.append((ev, info)))
line = least_squares(ts, ys, 1)
info = {ev: d for ev, d in events}

PX0, PX1, TMAX = 110, 600, 11.0
PY0, PY1, YMIN, YMAX = 500, 150, 3.0, 3.9


def px(t):
    return PX0 + (PX1 - PX0) * t / TMAX


def py(v):
    return PY0 - (PY0 - PY1) * (v - YMIN) / (YMAX - YMIN)


def num(v, d):
    return f"{v:.{d}f}".replace("-", "−")


s = Scene("Least-squares approximation")
# axes
s.label("o", px(0), py(YMIN), "")
s.label("xe", px(TMAX), py(YMIN), "")
s.label("ye", px(0), py(YMAX), "")
s.edge("ax", "o", "xe", style="muted", width=2)
s.edge("ay", "o", "ye", style="muted", width=2)
for v in (3.0, 3.2, 3.4, 3.6, 3.8):
    s.label(f"yt{v}", px(0) - 10, py(v) + 5, f"{v:.1f}%", size=12, anchor="end", style="muted")
for t in ts:
    s.label(f"xt{t}", px(t), py(YMIN) + 22, f"{int(t)}y", size=12, anchor="middle", style="muted")
s.label("xl", px(TMAX), py(YMIN) + 44, "maturity (years)", size=13, anchor="end", style="muted")
s.label("yl", px(0) - 50, py(YMAX) - 18, "yield", size=13, style="muted")
for i, (t, y) in enumerate(zip(ts, ys)):
    s.node(f"p{i}", px(t), py(y), "", r=7, style="blue")
    s.label(f"pl{i}", px(t), py(y) - 16, f"{y:.2f}", size=12, anchor="middle", style="blue")
s.label("note", 925, 548, "MGS yields by maturity (illustrative)", size=16, anchor="middle", style="blue")
s.count(SSE="–")
s.step("A bond desk sees Malaysian Government Securities yields at only <b>6 maturities</b>. It needs a smooth "
       "<b>yield curve</b> to price bonds at any maturity in between.",
       phase="Problem", title="Fit a yield curve to 6 bond yields", dur=4.4, still=True)

# ---- design matrix A
A = info["design"]["A"]
RX, CW, CH, RY = 700, 84, 40, 140
hdr = ["1", "t", "t²", "y"]
for j, h in enumerate(hdr):
    s.label(f"ah{j}", RX + j * (CW + 8) + CW / 2 + (18 if j == 3 else 0), RY - 10, h, size=14, weight=700,
            anchor="middle", style="blue" if j == 3 else "muted")
for i in range(m):
    for j in range(3):
        s.box(f"a{i}_{j}", RX + j * (CW + 8), RY + i * (CH + 8), f"{A[i][j]:g}", w=CW, h=CH)
    s.box(f"ay{i}", RX + 3 * (CW + 8) + 18, RY + i * (CH + 8), f"{ys[i]:.2f}", w=CW, h=CH, style="blue")
s.set("note", text="model: y(t) = c₀ + c₁t + c₂t²   →   6 equations, 3 unknowns")
s.step("Model the curve as <b>c₀ + c₁t + c₂t²</b>. Each bond gives one row of the design matrix A: "
       "6 equations but only 3 unknowns, so no curve passes through every point.",
       phase="Model", title="Overdetermined system A c ≈ y", dur=4.0)

k5 = ts.index(5.0)
for j in range(3):
    s.set(f"a{k5}_{j}", style="active")
s.set(f"ay{k5}", style="active")
s.set(f"p{k5}", style="active")
s.set("note", text=f"5-year row:  c₀·1 + c₁·5 + c₂·25 ≈ {ys[k5]:.2f}")
s.step("For example the 5-year bond: c₀ + 5c₁ + 25c₂ should be close to 3.52. Least squares makes the "
       "<b>sum of squared misses</b> as small as possible.", phase="Model", dur=3.4)
for j in range(3):
    s.set(f"a{k5}_{j}", style="default")
s.set(f"ay{k5}", style="blue")
s.set(f"p{k5}", style="blue")

# ---- normal equations
AtA, Aty = info["normal"]["AtA"], info["normal"]["Aty"]
s.remove(*[f"a{i}_{j}" for i in range(m) for j in range(3)], *[f"ay{i}" for i in range(m)],
         *[f"ah{j}" for j in range(4)])
NX, NW, NH, NY = 680, 92, 54, 190
s.label("nt", NX, NY - 40, "Normal equations  (AᵀA) c = Aᵀy", size=16, weight=700)
for i in range(3):
    for j in range(3):
        s.box(f"n{i}_{j}", NX + j * (NW + 8), NY + i * (NH + 10), f"{AtA[i][j]:g}", w=NW, h=NH)
    s.box(f"c{i}", NX + 3 * (NW + 8) + 8, NY + i * (NH + 10), f"c{'₀₁₂'[i]}", w=88, h=NH, style="muted")
    s.box(f"r{i}", NX + 3 * (NW + 8) + 120, NY + i * (NH + 10), f"{Aty[i]:.2f}", w=NW, h=NH, style="blue")
s.label("eqs", NX + 3 * (NW + 8) + 107, NY + NH + 10 + NH / 2 + 8, "=", size=26, weight=700, anchor="middle")
s.set("note", text="AᵀA[j][k] = Σ tʲ⁺ᵏ:  6 bonds, Σt = 28, Σt² = 188, …")
s.step("Setting the gradient of the squared error to zero gives the <b>normal equations</b>: a small 3 × 3 system. "
       "AᵀA holds sums of powers of the maturities, Aᵀy weighted sums of yields.",
       phase="Normal equations", title="Squash 6 equations into 3", dur=4.2, still=True)

for nm in ("n0_2", "n1_1", "n2_0"):
    s.set(nm, style="active")
s.set("r0", style="chosen")
s.set("note", text="every entry with j + k = 2 is Σ t² = 1 + 4 + 9 + 25 + 49 + 100 = 188")
s.step("AᵀA is symmetric and constant along anti-diagonals: entry (j, k) only depends on j + k. "
       f"Aᵀy[0] = Σ yields = <b>{Aty[0]:.2f}</b>. Forming it costs Θ(m n²) for m bonds and n coefficients.",
       phase="Normal equations", dur=3.6)
for nm in ("n0_2", "n1_1", "n2_0"):
    s.set(nm, style="default")
s.set("r0", style="blue")

c = info["solved"]["c"]
for i in range(3):
    s.set(f"c{i}", text=num(c[i], 4), style="done")
s.set("note", text="c = A⁺y with A⁺ = (AᵀA)⁻¹Aᵀ, computed by LUP-SOLVE on the 3 × 3 system")
s.step(f"AᵀA is symmetric positive definite, so LUP solves it safely: c₀ = <b>{num(c[0], 4)}</b>, "
       f"c₁ = <b>{num(c[1], 4)}</b>, c₂ = <b>{num(c[2], 4)}</b>. The negative c₂ bends the curve flat at the long end.",
       phase="Solve", title="Solve the normal equations", dur=4.0)

# ---- draw the curve and residuals
grid = [0.5 * k for k in range(1, 22)]
for k, t in enumerate(grid):
    s.label(f"q{k}", px(t), py(evaluate(quad, t)), "")
for k in range(len(grid) - 1):
    s.edge(f"qe{k}", f"q{k}", f"q{k + 1}", style="done", width=4)
for i, t in enumerate(ts):
    s.label(f"f{i}", px(t), py(evaluate(quad, t)), "")
    s.edge(f"res{i}", f"p{i}", f"f{i}", style="red", width=2)
    s.hide(f"pl{i}")
q_sse = sse(quad, ts, ys)
s.count(SSE=num(q_sse, 4))
r = [y - evaluate(quad, t) for t, y in zip(ts, ys)]
s.label("rt", 680, 418, "residual = quote − curve (basis points)", size=14, weight=700, style="red")
for i, t in enumerate(ts):
    s.box(f"rb{i}", 680 + i * 92, 430, f"{num(r[i] * 100, 1)}", sub=f"{int(t)}y", w=84, h=52, style="red")
s.set("note", text="green = fitted curve;  red = residuals (misses)")
s.step(f"The fitted curve passes <b>between</b> the points. The residuals (red) are a few basis points; their squares add up to "
       f"only <b>{num(q_sse, 4)}</b>, the smallest any quadratic can achieve.",
       phase="Fit", title="The least-squares yield curve", dur=4.2, still=True)

worst = max(range(m), key=lambda i: abs(r[i]))
s.set(f"p{worst}", style="active")
s.set(f"res{worst}", style="active")
s.set(f"rb{worst}", style="active")
s.set("note", text=f"residual vector r = y − Ac is orthogonal to every column of A:  Aᵀr = 0")
s.step(f"The biggest miss is the {int(ts[worst])}-year bond ({num(r[worst] * 100, 1)} basis points): a sign it is "
       "slightly cheap or rich relative to the curve. Geometrically, the residuals are orthogonal to the columns of A.",
       phase="Fit", dur=4.2)
s.set(f"p{worst}", style="blue")
s.set(f"res{worst}", style="red")
s.set(f"rb{worst}", style="red")

for k, t in enumerate(grid):
    s.label(f"l{k}", px(t), py(evaluate(line, t)), "")
for k in range(len(grid) - 1):
    s.edge(f"le{k}", f"l{k}", f"l{k + 1}", style="muted", width=3)
l_sse = sse(line, ts, ys)
s.set("note", text=f"grey = best straight line: SSE {num(l_sse, 4)}   vs   quadratic {num(q_sse, 4)}")
s.step(f"For comparison, the best <b>straight line</b> (same method, 2 basis functions) misses by "
       f"{num(l_sse, 4)}, about 7 times more: yields rise fast at the short end and flatten later.",
       phase="Compare", title="Why a quadratic basis", dur=4.2)
s.remove(*[f"le{k}" for k in range(len(grid) - 1)], *[f"l{k}" for k in range(len(grid))])

for nm, t in (("i4", 4.0), ("i8", 8.0)):
    v = evaluate(quad, t)
    s.node(nm, px(t), py(v), "", r=10, style="chosen")
    s.label(nm + "t", px(t) + (0 if nm == "i8" else 8), py(v) + (-20 if nm == "i8" else 32), f"{int(t)}y {v:.3f}%", size=13, weight=700, anchor="middle", style="active")
s.set("note", text=f"y(t) = {num(c[0], 4)} + {num(c[1], 4)} t − {num(-c[2], 4)} t²")
s.step(f"Done: the curve prices maturities with no quoted bond, e.g. <b>4 years at {evaluate(quad, 4):.3f}%</b> and "
       f"<b>8 years at {evaluate(quad, 8):.3f}%</b>. Total cost: Θ(mn²) to form AᵀA plus Θ(n³) to solve.",
       phase="Done", title="Read yields off the curve", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
