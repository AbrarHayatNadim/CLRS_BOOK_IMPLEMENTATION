"""Animation trace for RECURSIVE-FFT polynomial multiplication, driven by the real implementation's hook.
Top half: the recursion tree of A's FFT (coefficients split into even/odd halves, then combined by butterflies).
Then the pipeline: DFT(a), DFT(b), pointwise product, inverse DFT, carries."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from fft import carry, digits, load, multiply_polynomials, next_pow2, recursive_fft  # noqa: E402

x_str, y_str = load(HERE.parent / "data" / "numbers.csv")[0]
da, db = digits(x_str), digits(y_str)
n = next_pow2(len(da) + len(db) - 1)
events = []
coeffs = multiply_polynomials(da, db, hook_a=lambda ev, info: events.append((ev, info)))
pa = [complex(v, 0.0) for v in da] + [0j] * (n - len(da))
pb = [complex(v, 0.0) for v in db] + [0j] * (n - len(db))
fa, fb = recursive_fft(pa), recursive_fft(pb)
prod = [fa[k] * fb[k] for k in range(n)]
inv = [v / n for v in recursive_fft(prod, invert=True)]
product = carry(coeffs)

W, GAP = 128, 14
ROWS = [112, 217, 322, 427]
H = 58


def X(slot):
    return row_x(n, slot, W, GAP)


def c(v):
    """Short complex text: 1 decimal, minus sign as −."""
    re, im = round(v.real, 1), round(v.imag, 1)
    re = 0.0 if abs(re) < 0.05 else re
    im = 0.0 if abs(im) < 0.05 else im

    def t(z):
        return (f"{z:.0f}" if z == int(z) else f"{z:.1f}").replace("-", "−")
    if im == 0:
        return t(re)
    if re == 0:
        return t(im) + "i"
    return t(re) + ("+" if im > 0 else "−") + t(abs(im)) + "i"


# slot of each (depth, original index): contiguous groups, even half first (the recursion order)
slot = {}


def lay(idx, depth, start):
    for p, i in enumerate(idx):
        slot[(depth, i)] = start + p
    if len(idx) > 1:
        lay(idx[0::2], depth + 1, start)
        lay(idx[1::2], depth + 1, start + len(idx) // 2)


lay(list(range(n)), 0, 0)
depth_of = {n >> d: d for d in range(4)}

s = Scene("Fast Fourier transform")
s.label("q", 640, 130, f"{x_str} × {y_str} = ?", size=34, weight=800, anchor="middle")
for i in range(n):
    s.box(f"A{i}", X(i), 205, str(int(pa[i].real)), sub=f"a{i}", w=W, h=H, style=None if i < len(da) else "muted")
    s.box(f"B{i}", X(i), 330, str(int(pb[i].real)), sub=f"b{i}", w=W, h=H, style=None if i < len(db) else "muted")
s.label("la", X(0), 195, f"digits of {x_str}, lowest first", size=14, weight=700, style="muted")
s.label("lb", X(0), 320, f"digits of {y_str}, lowest first", size=14, weight=700, style="muted")
s.label("note", 640, 528, "", size=17, anchor="middle", style="blue")
s.label("note2", 640, 556, "", size=15, anchor="middle", style="muted")
s.count(butterflies=0)
s.step(f"Arbitrary-precision libraries multiply numbers with millions of digits. The trick on a small case: "
       f"<b>{x_str} × {y_str}</b>. Each number's digits become the coefficients of a polynomial.",
       phase="Problem", title="Multiply big integers with the FFT", dur=3.8, still=True)

s.set("note", text="A(x) = 4 + 3x + 2x² + x³,   B(x) = 8 + 7x + 6x² + 5x³,   answer = (A·B)(10)")
s.set("note2", text="the product has degree 6 (7 coefficients): pad both to n = 8, a power of 2")
s.step("Multiplying the polynomials directly takes Θ(n²) digit products. The FFT does it in <b>Θ(n lg n)</b>: "
       "evaluate at n points, multiply the values, interpolate back.",
       phase="Plan", title="Evaluate, multiply, interpolate", dur=3.6)

# ---- roots of unity
s.hide(*[f"A{i}" for i in range(n)], *[f"B{i}" for i in range(n)], "la", "lb", "q")
for k in range(n):
    ang = 2 * math.pi * k / n
    s.node(f"w{k}", 640 + 150 * math.cos(ang), 285 - 150 * math.sin(ang), f"ω{'⁰¹²³⁴⁵⁶⁷'[k]}", r=24,
           style="blue" if k in (1, 5) else None)
s.label("c0", 640, 285, "")
s.edge("wx", "w1", "w5", style="blue", width=2)
s.set("note", text="ω = e^(2πi/8):  8 points evenly spaced on the unit circle")
s.set("note2", text="ω^(k+4) = −ω^k, so squaring the 8 roots gives only the 4 fourth roots (halving lemma)")
s.step("The FFT evaluates at the <b>8 complex 8th roots of unity</b>. Opposite roots (ω¹ and ω⁵) are negatives "
       "of each other, so their squares coincide: each half-size subproblem needs only 4 points.",
       phase="Roots of unity", title="Where to evaluate: roots of unity", dur=4.0, still=True)
s.remove(*[f"w{k}" for k in range(n)], "c0", "wx")

# ---- divide: recursion tree of A
for i in range(n):
    s.set(f"A{i}", x=X(slot[(0, i)]), y=ROWS[0])
s.show(*[f"A{i}" for i in range(n)])
s.remove("la", "lb", "q", *[f"B{i}" for i in range(n)])
for d in (1, 2, 3):
    for i in range(n):
        s.box(f"t{d}_{i}", X(slot[(d, i)]), ROWS[d], str(int(pa[i].real)), sub=f"a{i}", w=W, h=H)
        s.hide(f"t{d}_{i}")
s.set("note", text="A(x) = A_even(x²) + x · A_odd(x²)")
s.set("note2", text="A_even = 4 + 2x (a0, a2, …)   A_odd = 3 + 1x (a1, a3, …)")
s.show(*[f"t1_{i}" for i in range(n)])
s.rect("g1a", X(0) - 6, ROWS[1] - 6, 4 * W + 3 * GAP + 12, H + 12, style="blue")
s.rect("g1b", X(4) - 6, ROWS[1] - 6, 4 * W + 3 * GAP + 12, H + 12, style="muted")
s.step("Divide: split the coefficients by index parity. A(x) = A_even(x²) + x·A_odd(x²), two polynomials of "
       "half the size, evaluated at the 4 squared roots.", phase="Divide", title="Split into even and odd halves",
       dur=3.6)
s.show(*[f"t2_{i}" for i in range(n)], *[f"t3_{i}" for i in range(n)])
s.set("note", text="keep splitting until each piece is one coefficient: lg 8 = 3 levels")
s.set("note2", text="bottom row = bit-reversed order: a0 a4 a2 a6 a1 a5 a3 a7")
s.step("Recurse until every subproblem has <b>one coefficient</b>; the DFT of a single coefficient is the "
       "coefficient itself. The leaves end up in bit-reversed order.", phase="Divide", dur=3.4, still=True)

# ---- combine (driven by the hook's combine events)
done_bf = 0
shown = set()
for ev, info in events:
    if ev != "combine":
        continue
    m = info["n"]
    d = depth_of[m]
    idx, y = info["idx"], info["y"]
    first = d not in shown
    shown.add(d)
    for k in range(m):
        tgt = f"A{idx[k]}" if d == 0 else f"t{d}_{idx[k]}"
        s.set(tgt, text=c(y[k]), sub=f"y{k}", style="chosen" if first else "done")
    done_bf += m // 2
    if first:
        ch = d + 1
        half = m // 2
        kids0, kids1 = idx[0::2], idx[1::2]
        for k in range(half):            # butterflies: y0_k and y1_k feed y_k and y_{k+half}
            src0, src1 = f"t{ch}_{kids0[k]}", f"t{ch}_{kids1[k]}"
            dst0 = f"A{idx[k]}" if d == 0 else f"t{d}_{idx[k]}"
            dst1 = f"A{idx[k + half]}" if d == 0 else f"t{d}_{idx[k + half]}"
            for e, (a_, b_) in enumerate(((src0, dst0), (src1, dst0), (src0, dst1), (src1, dst1))):
                hot = k == (1 if m == 4 else 0)
                s.edge(f"bf{m}_{k}_{e}", a_, b_, style="active" if hot else "muted", width=2.5 if hot else 1.5)
            s.set(src0, style="active" if k == (1 if m == 4 else 0) else "blue")
            s.set(src1, style="active" if k == (1 if m == 4 else 0) else "blue")
        s.count(butterflies=done_bf)
        y0, y1 = info["y0"], info["y1"]
        if m == 2:
            msg = (f"Combine pairs with one <b>butterfly</b> each: y₀ = y0₀ + ω⁰·y1₀ and y₁ = y0₀ − ω⁰·y1₀. "
                   f"Here {c(y0[0])} and {c(y1[0])} give {c(y[0])} and {c(y[1])}.")
            note = "y_k = y0_k + ω^k y1_k,    y_(k+n/2) = y0_k − ω^k y1_k"
        elif m == 4:
            msg = (f"Size 4: ω = i. The second butterfly gives {c(y0[1])} + i·{c(y1[1])} = <b>{c(y[1])}</b>: "
                   f"the first complex values appear.")
            note = "4 outputs from two 2-point DFTs, ω₄ = i"
        else:
            msg = (f"Size 8: four butterflies with ω₈ = e^(2πi/8) give A at all 8 roots. y₀ = <b>{c(y[0])}</b> = "
                   f"A(1), the digit sum 4+3+2+1.")
            note = "DFT of a: A evaluated at ω⁰ … ω⁷"
        s.set("note", text=note)
        s.set("note2", text=f"level n = {m}: {n // m} subproblem{'s' if n // m > 1 else ''} × {m // 2} butterflies")
        s.step(msg, phase=f"Combine n = {m}", title="Combine with butterflies", dur=3.6, still=(m == 4))
        s.remove(*[f"bf{m}_{k}_{e}" for k in range(half) for e in range(4)])
        for i in range(n):
            s.set(f"t{ch}_{i}", style="done")
        for k in range(m):
            tgt = f"A{idx[k]}" if d == 0 else f"t{d}_{idx[k]}"
            s.set(tgt, style="done")

s.count(butterflies=done_bf)
s.step(f"Every level does n/2 butterflies and there are lg n levels: <b>{done_bf} = (8/2)·3</b> butterflies "
       f"instead of 64 multiplications for direct evaluation at 8 points.", phase="Combine n = 8", dur=3.2)

# ---- pipeline
s.remove(*[f"t{d}_{i}" for d in (1, 2, 3) for i in range(n)], "g1a", "g1b")
LBL = 20
s.label("p0", LBL, ROWS[0] - 8, "A(ωᵏ)", size=14, weight=700, style="done")
for k in range(n):
    s.set(f"A{k}", x=X(k), sub=f"k = {k}", text=c(fa[k]), style="done")
    s.box(f"FB{k}", X(k), ROWS[1], c(fb[k]), sub=f"k = {k}", w=W, h=H, style="blue")
s.label("p1", LBL, ROWS[1] - 8, "B(ωᵏ)", size=14, weight=700, style="blue")
s.count(butterflies=2 * done_bf)
s.set("note", text="same RECURSIVE-FFT on the digits of " + y_str)
s.set("note2", text="")
s.step(f"Run the same FFT on the digits of {y_str}: B at the 8 roots, another Θ(n lg n).",
       phase="Evaluate B", title="Evaluate both polynomials", dur=3.0)

for k in range(n):
    s.box(f"P{k}", X(k), ROWS[2], c(prod[k]), sub=f"k = {k}", w=W, h=H, style="chosen")
s.label("p2", LBL, ROWS[2] - 8, "C = A·B", size=14, weight=700, style="active")
s.set("note", text="C(ωᵏ) = A(ωᵏ) · B(ωᵏ):  n complex multiplications, Θ(n)")
s.step(f"Pointwise multiply: the product polynomial's value at each root is just the product of the values. "
       f"C(1) = 10 × 26 = <b>{c(prod[0])}</b>.", phase="Multiply", title="Multiply point by point", dur=3.4)
for k in range(n):
    s.set(f"P{k}", style="default")

for k in range(n):
    s.box(f"C{k}", X(k), ROWS[3], c(inv[k]), sub=f"c{k}", w=W, h=H, style="done" if k < len(coeffs) else "muted")
s.label("p3", LBL, ROWS[3] - 8, "coefficients", size=14, weight=700, style="done")
s.count(butterflies=3 * done_bf)
s.set("note", text="inverse DFT = same FFT with ω⁻¹, then divide by n")
s.step(f"Interpolate with the <b>inverse FFT</b> (ω replaced by ω⁻¹, results divided by 8). Out come integer "
       f"coefficients: {' '.join(str(v) for v in coeffs)}, the digit convolution.",
       phase="Interpolate", title="Back to coefficients", dur=3.8)

s.set("note", text=" + ".join(f"{v}·10{'⁰¹²³⁴⁵⁶'[k]}" for k, v in enumerate(coeffs)) + f"  =  {int(product):,}")
s.set("note2", text="carries: 32 → 2 carry 3,  52+3 = 55 → 5 carry 5, …")
s.step(f"Finally evaluate at x = 10 by propagating carries: <b>{x_str} × {y_str} = {int(product):,}</b>. "
       f"Three FFTs, {3 * done_bf} butterflies: Θ(n lg n) instead of Θ(n²).",
       phase="Done", title="Carry the digits: the product", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
