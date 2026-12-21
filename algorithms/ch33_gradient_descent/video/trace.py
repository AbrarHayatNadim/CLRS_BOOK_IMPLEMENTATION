"""Animation trace for gradient descent, driven by the real implementation's hook.
Left: segments' default rate vs utilisation with the current fitted line.
Top right: the path of (b, w) in parameter space. Bottom right: the loss curve over iterations."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from gradient_descent import GAMMA, T, closed_form, gradient, gradient_descent, load, loss  # noqa: E402

d = load(HERE.parent / "data" / "utilisation_defaults.csv")
pts = []
avg, last = gradient_descent(lambda p: gradient(p, d.x, d.y), (0.0, 0.0), GAMMA, T,
                             lambda t, p, g: pts.append((p, g, loss(p, d.x, d.y))))
pts.append((last, gradient(last, d.x, d.y), loss(last, d.x, d.y)))       # x(T)
cw, cb = closed_form(d.x, d.y)

# scatter panel
SX0, SX1, UMAX = 90, 570, 90.0
SY0, SY1, YMAX = 505, 140, 5.0
# parameter panel (b across, w up)
PX0, PX1, BMAX = 700, 1000, 3.0
PY0, PY1, WMAX = 330, 130, 0.6
# loss panel
LX0, LX1 = 700, 1220
LY0, LY1, LMAX = 545, 405, 8.5


def sx(u):
    return SX0 + (SX1 - SX0) * u / UMAX


def sy(v):
    return SY0 - (SY0 - SY1) * v / YMAX


def pbx(b):
    return PX0 + (PX1 - PX0) * b / BMAX


def pwy(w):
    return PY0 - (PY0 - PY1) * w / WMAX


def lx(t):
    return LX0 + (LX1 - LX0) * t / T


def ly(v):
    return LY0 - (LY0 - LY1) * v / LMAX


def line_y(p, u):
    return p[1] + p[0] * (u - d.xbar) / 10.0


def ends(p, ua=5.0, ub=88.0):
    """Line endpoints in pixels, clipped to the plot's default-rate range [0, YMAX]."""
    out = []
    for u in (ua, ub):
        v = line_y(p, u)
        if p[0] != 0 and not 0 <= v <= YMAX:
            v = min(max(v, 0.0), YMAX)
            u = d.xbar + 10.0 * (v - p[1]) / p[0]
        out.append((sx(u), sy(v)))
    return out


s = Scene("Gradient descent")


def axes(prefix, x0, y0, x1, y1):
    s.label(prefix + "o", x0, y0, "")
    s.label(prefix + "x", x1, y0, "")
    s.label(prefix + "y", x0, y1, "")
    s.edge(prefix + "ax", prefix + "o", prefix + "x", style="muted", width=2)
    s.edge(prefix + "ay", prefix + "o", prefix + "y", style="muted", width=2)


axes("s", SX0, SY0, SX1, SY1)
for u in (20, 40, 60, 80):
    s.label(f"su{u}", sx(u), SY0 + 20, f"{u}%", size=12, anchor="middle", style="muted")
for v in (1, 2, 3, 4, 5):
    s.label(f"sv{v}", SX0 - 8, sy(v) + 4, f"{v}%", size=12, anchor="end", style="muted")
s.label("sxl", SX1, SY0 + 42, "card utilisation", size=13, anchor="end", style="muted")
s.label("syl", SX0 - 40, SY1 - 18, "default rate", size=13, style="muted")
for i, (u, y) in enumerate(zip(d.util, d.y)):
    s.node(f"d{i}", sx(u), sy(y), "", r=8, style="blue")
    s.label(f"dl{i}", sx(u), sy(y) - 14, f"{y:.1f}", size=12, anchor="middle", style="blue")
s.count(t=0, loss="–")
s.step("A card issuer groups customers by <b>credit utilisation</b> (10% to 80% of the limit) and sees the "
       "<b>default rate</b> climb. It wants a straight-line risk model, fitted by minimising the squared error.",
       phase="Problem", title="Fit a credit-risk line", dur=4.2, still=True)

# model line (two anchors) + panels
(ax_, ay_), (bx_, by_) = ends(pts[0][0])
s.label("la", ax_, ay_, "")
s.label("lb", bx_, by_, "")
s.edge("line", "la", "lb", style="active", width=4)
axes("p", PX0, PY0, PX1, PY1)
s.label("pt", PX0, PY1 - 22, "parameters: path of (b, w)", size=14, weight=700)
s.label("pxl", PX1, PY0 + 40, "b = default rate at 45% use →", size=12, anchor="end", style="muted")
s.label("pyl", PX0 - 8, PY1 + 4, "w", size=13, weight=700, anchor="end", style="muted")
for b in (1, 2, 3):
    s.label(f"pb{b}", pbx(b), PY0 + 20 if b < 3 else PY0 - 6, "" if b == 3 else str(b), size=12, anchor="middle",
            style="muted")
s.label("pw", PX0 - 8, pwy(0.5) + 4, "0.5", size=12, anchor="end", style="muted")
axes("l", LX0, LY0, LX1, LY1)
s.label("lt", LX0, LY1 - 12, "loss f(w, b) by iteration t", size=14, weight=700)
s.label("lxl", LX1, LY0 + 20, f"t = {T}", size=12, anchor="end", style="muted")
s.label("ly8", LX0 - 8, ly(8) + 4, "8", size=12, anchor="end", style="muted")
s.node("q0", pbx(0), pwy(0), "", r=7, style="active")
s.label("k0", lx(0), ly(pts[0][2]), "")
s.box("ro", 1030, 140, "", sub="", w=210, h=110, style="blue")
s.hide("ro")
s.set("ro", text=f"w 0.000  b 0.000", sub=f"f = {pts[0][2]:.3f}")
s.show("ro")
s.count(t=0, loss=f"{pts[0][2]:.3f}")
s.step("Model: default rate = <b>b + w·x</b> with x = (utilisation − 45%)/10. Start from w = b = 0 (a flat line at "
       f"zero): mean squared error f = <b>{pts[0][2]:.3f}</b>.", phase="Start", title="Start anywhere: w = b = 0", dur=3.8)

g0 = pts[0][1]
s.set("ro", text=f"∇f = ({g0[0]:.2f}, {g0[1]:.2f})", sub="gradient: direction of steepest increase", style="active")
s.step(f"The gradient (∂f/∂w, ∂f/∂b) = <b>({g0[0]:.2f}, {g0[1]:.2f})</b> points uphill. Gradient descent steps "
       f"the other way, scaled by the step size γ = {GAMMA}: x(t+1) = x(t) − γ ∇f(x(t)).",
       phase="Gradient", title="Step against the gradient", dur=4.0)

SHOW = [1, 2, 3, 5, 8, 12, 20, 30, 50, T]
prev = 0
drawn = 0
for t in SHOW:
    p, g, f = pts[t]
    (ax_, ay_), (bx_, by_) = ends(p)
    s.set("la", x=ax_, y=ay_)
    s.set("lb", x=bx_, y=by_)
    s.node(f"q{t}", pbx(p[1]), pwy(p[0]), "", r=6 if t != T else 9, style="active" if t != T else "done")
    s.edge(f"qe{t}", f"q{prev}", f"q{t}", style="active", width=2)
    s.set(f"q{prev}", style="blue")
    for k in range(drawn + 1, t + 1):
        s.label(f"k{k}", lx(k), ly(pts[k][2]), "")
        s.edge(f"ke{k}", f"k{k - 1}", f"k{k}", style="red", width=3)
    drawn = t
    s.set("ro", text=f"w {p[0]:.3f}  b {p[1]:.3f}", sub=f"f = {f:.4f}", style="blue")
    s.count(t=t, loss=f"{f:.4f}")
    if t == 1:
        msg = (f"One step: w jumps to {p[0]:.3f} and b to {p[1]:.3f}. The line tilts up and rises; the loss falls "
               f"from {pts[0][2]:.2f} to <b>{f:.2f}</b>.")
    elif t == 3:
        msg = "The slope w is almost right already: its direction is steep, so big gradient components fix it fast."
    elif t == 8:
        msg = (f"Now w has settled near {p[0]:.3f} and only b is still climbing: the path in parameter space turns "
               "and runs along the valley floor.")
    elif t == 12:
        msg = (f"t = 12: the slope w = {p[0]:.3f} has converged, the level b = {p[1]:.3f} is still climbing. "
               f"The loss curve shows the pattern: fast early progress, slower later. Loss <b>{f:.4f}</b>.")
    elif t == 20:
        msg = f"t = 20: loss {f:.3f}. Each step shrinks b's error by a factor 1 − 2γ = 0.9, so progress slows down."
    elif t == T:
        msg = (f"After T = {T} steps: w = <b>{p[0]:.4f}</b>, b = <b>{p[1]:.4f}</b>, loss {f:.4f}. The line runs "
               "through the middle of the data.")
    else:
        msg = f"t = {t}: w = {p[0]:.3f}, b = {p[1]:.3f}, loss <b>{f:.4f}</b>."
    s.step(msg, phase=f"step {t}", title="Descend step by step", dur=3.4 if t in (1, 3, 8, 12, 20, T) else 2.0,
           still=(t in (1, 12)))
    prev = t

s.node("cf", pbx(cb), pwy(cw), "★", r=11, style="done")
s.node("av", pbx(avg[1]), pwy(avg[0]), "x̄", r=12, style="muted")
s.set("ro", text=f"★ ({cw:.4f}, {cb:.4f})", sub=f"CLRS average x̄ ({avg[0]:.3f}, {avg[1]:.3f})", style="done")
s.set("line", style="done")
s.step(f"Check: the closed-form least-squares answer (★) is w = {cw:.4f}, b = {cb:.4f}; the last iterate is within "
       f"0.001. CLRS returns the <i>average</i> iterate x̄, which lags here (b = {avg[1]:.3f}) but carries the "
       f"guarantee for any convex f.", phase="Check", title="Compare with the exact solution", dur=4.4)
s.step(f"Risk model: default rate ≈ <b>{last[1]:.2f}% + {last[0]:.2f} pp per extra 10% of utilisation</b> "
       f"(centred at 45%). Each step costs Θ(m) for m segments; no matrix inversion needed.",
       phase="Done", title="A credit-risk line by gradient descent", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
