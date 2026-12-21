"""Animation trace for Strassen's algorithm, driven by the real implementation's hook.
Top: flights A (origin -> hub) x flights B (hub -> destination) = itineraries C.
Middle: the 10 sums S1..S10. Bottom: the 7 products P1..P7 (each a recursive Strassen call)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from strassen import C_DEF, P_DEF, S_DEF, Stats, load_matrix, strassen  # noqa: E402

origins, hubs, A = load_matrix(HERE.parent / "data" / "origin_to_hub.csv")
_, dests, B = load_matrix(HERE.parent / "data" / "hub_to_dest.csv")
n = 4
CW, CH, GAP, QG, Y0 = 50, 34, 4, 10, 130
GX = {"A": 110, "B": 420, "C": 920}
MW, MH, MG = 38, 26, 3                   # mini 2 x 2 grids for S and P


def cx(g, j):
    return GX[g] + j * (CW + GAP) + (QG if j >= 2 else 0)


def cy(i):
    return Y0 + i * (CH + GAP) + (QG if i >= 2 else 0)


s = Scene("Strassen's algorithm")
for g, title, rows, cols, M in (("A", "Flights A: origin → hub", origins, hubs, A),
                                ("B", "Flights B: hub → destination", None, dests, B),
                                ("C", "Itineraries C = A × B", origins, dests, None)):
    s.label(f"t{g}", GX[g] - (40 if rows else 0), Y0 - 34, title, size=15, weight=700)
    for j, c in enumerate(cols):
        s.label(f"c{g}{j}", cx(g, j) + CW / 2, Y0 - 8, c, size=12, weight=700, anchor="middle", style="muted")
    if rows:
        for i, r in enumerate(rows):
            s.label(f"r{g}{i}", GX[g] - 8, cy(i) + CH / 2 + 5, r, size=12, weight=700, anchor="end", style="muted")
    for i in range(n):
        for j in range(n):
            s.box(f"{g}{i}_{j}", cx(g, j), cy(i), "" if M is None else M[i][j], w=CW, h=CH,
                  style="muted" if M is None else None)
s.label("x", 382, cy(2) - 3, "×", size=28, weight=700, anchor="middle")
s.label("eq", 760, cy(2) - 3, "=", size=28, weight=700, anchor="middle")
s.label("formula", 640, 522, "", size=16, anchor="middle", style="blue")
s.label("lg", 640, 556, "KUL Kuala Lumpur · PEN Penang · BKI Kota Kinabalu · KCH Kuching  |  DAC Dhaka · DEL Delhi · "
        "SYD Sydney · NRT Tokyo", size=12, anchor="middle", style="muted")
s.count(multiplications=0, additions=0)
s.step("Flights per day from 4 Malaysian airports to 4 hubs (A) and from the hubs on to 4 destinations (B). "
       "Each pair of legs is an itinerary, so <b>itineraries = A × B</b>.",
       phase="Problem", title="Count two-leg itineraries", dur=3.6, still=True)


def qr(g, qi, qj):
    return f"q{g}{qi}{qj}"


for g in "ABC":
    for qi in range(2):
        for qj in range(2):
            s.rect(qr(g, qi, qj), cx(g, 2 * qj) - 4, cy(2 * qi) - 4, 2 * CW + GAP + 8, 2 * CH + GAP + 8, style="muted")
s.set("formula", text="Standard divide and conquer: C11 = A11·B11 + A12·B21  →  8 half-size products")
s.step("Split each matrix into 2 × 2 quadrants. Plain divide and conquer needs <b>8</b> half-size products "
       "(64 scalar multiplications here). Strassen needs only <b>7</b>.",
       phase="Divide", title="Quadrants: 8 products or 7?", dur=3.6)

events = []
st = Stats()


def hook(ev, depth, *rest):
    if depth == 0:
        events.append((ev, rest, st.multiplications, st.additions))


C = strassen(A, B, st, on_step=hook)
S = events[0][1][0]

SX0, SSP = 92, 113
for k in range(10):
    x = SX0 + k * SSP
    s.label(f"sl{k}", x + MW + MG / 2, 322, f"S{k + 1} = {S_DEF[k].replace(' ', '')}", size=12, weight=700,
            anchor="middle", style="blue")
    for i in range(2):
        for j in range(2):
            s.box(f"S{k}_{i}{j}", x + j * (MW + MG), 330 + i * (MH + MG), str(S[k][i][j]).replace("-", "−"), w=MW, h=MH, style="blue")
s.set("formula", text="S1…S10: sums and differences of quadrants, 10 × 4 = 40 scalar additions")
s.count(multiplications=0, additions=events[0][3])
s.step("Step 2: form <b>10 sums and differences</b> S1…S10 of quadrants. Additions are cheap: Θ(n²) work, "
       "no multiplications yet.", phase="Sums", title="Ten sums of quadrants", dur=3.6, still=True)
for k in range(10):
    for i in range(2):
        for j in range(2):
            s.set(f"S{k}_{i}{j}", style="default")

PX0, PSP = 123, 159
for k in range(7):
    x = PX0 + k * PSP
    s.label(f"pl{k}", x + MW + MG / 2, 422, f"P{k + 1} = {P_DEF[k]}", size=12, weight=700, anchor="middle", style="muted")
    for i in range(2):
        for j in range(2):
            s.box(f"P{k}_{i}{j}", x + j * (MW + MG), 430 + i * (MH + MG), "", w=MW, h=MH, style="muted")

OPER = {"A11": ("A", 0, 0), "A22": ("A", 1, 1), "B11": ("B", 0, 0), "B22": ("B", 1, 1)}


def clear():
    for g in "ABC":
        for qi in range(2):
            for qj in range(2):
                s.set(qr(g, qi, qj), style="muted")
    for k in range(10):
        for i in range(2):
            for j in range(2):
                s.set(f"S{k}_{i}{j}", style="default")


def light_operand(name):
    if name in OPER:
        g, qi, qj = OPER[name]
        s.set(qr(g, qi, qj), style="active")
    else:
        k = int(name[1:]) - 1
        for i in range(2):
            for j in range(2):
                s.set(f"S{k}_{i}{j}", style="active")


WHY = {0: "Each P is a 2 × 2 product, computed by Strassen itself: <b>7 scalar multiplications</b>, not 8.",
       1: "P2 multiplies a sum of A's top quadrants by B22.",
       4: "It equals (A11 + A22)(B11 + B22), the one product used by both diagonal quadrants C11 and C22."}
products = [e for e in events if e[0] == "product"]
for (ev, (k, P), mu, ad) in products:
    clear()
    for name in P_DEF[k].split("·"):
        light_operand(name)
    for i in range(2):
        for j in range(2):
            s.set(f"P{k}_{i}{j}", text=str(P[i][j]).replace("-", "−"), style="chosen")
    s.set(f"pl{k}", style="default")
    s.count(multiplications=mu, additions=ad)
    s.set("formula", text=f"P{k + 1} = {P_DEF[k]}  (recursive call on 2 × 2: 7 multiplications)")
    if k in WHY:
        s.step(f"<b>P{k + 1} = {P_DEF[k]}</b>. {WHY[k]}", phase=f"P{k + 1}", title="Seven recursive products",
               dur=3.0 if k == 0 else 2.4, still=(k == 4))
    else:
        s.step(f"<b>P{k + 1} = {P_DEF[k]}</b>: {mu} scalar multiplications so far.", phase=f"P{k + 1}", dur=1.8)
    for i in range(2):
        for j in range(2):
            s.set(f"P{k}_{i}{j}", style="default")
clear()

USE = [[5, 4, 2, 6], [1, 2], [3, 4], [5, 1, 3, 7]]
_, (Cfull,), mu, ad = events[-1]
ad_run = products[-1][3]
EXTRA = [12, 4, 4, 12]
for q, (qi, qj) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
    clear()
    for k in range(7):
        for i in range(2):
            for j in range(2):
                s.set(f"P{k}_{i}{j}", style="active" if k + 1 in USE[q] else "default")
    s.set(qr("C", qi, qj), style="active")
    for i in range(2):
        for j in range(2):
            s.set(f"C{qi * 2 + i}_{qj * 2 + j}", text=Cfull[qi * 2 + i][qj * 2 + j], style="done")
    s.set("formula", text=f"C{qi + 1}{qj + 1} = {C_DEF[q]}")
    ad_run += EXTRA[q]
    s.count(multiplications=mu, additions=ad_run)
    msgs = ["Step 4: combine with additions only. <b>C11 = P5 + P4 − P2 + P6</b>: the unwanted terms cancel exactly, "
            "leaving A11·B11 + A12·B21.",
            "<b>C12 = P1 + P2</b> = A11·B12 + A12·B22: Kuala Lumpur and Penang to Sydney and Tokyo.",
            "<b>C21 = P3 + P4</b>: Kota Kinabalu and Kuching to Dhaka and Delhi.",
            "<b>C22 = P5 + P1 − P3 − P7</b> completes the itinerary table."]
    s.step(msgs[q], phase="Combine", title="Combine the seven products", dur=3.4 if q in (0, 3) else 2.4,
           still=(q == 0))
clear()
assert ad_run == st.additions
for k in range(7):
    for i in range(2):
        for j in range(2):
            s.set(f"P{k}_{i}{j}", style="muted")
for k in range(10):
    for i in range(2):
        for j in range(2):
            s.set(f"S{k}_{i}{j}", style="muted")
s.set("formula", text=f"Strassen: {st.multiplications} multiplications + {st.additions} additions   vs   "
      f"standard: 64 multiplications + 48 additions")
s.count(multiplications=st.multiplications, additions=st.additions)
s.step("T(n) = 7T(n/2) + Θ(n²) = <b>Θ(n^lg 7) ≈ Θ(n^2.81)</b>. At n = 4 it trades 15 multiplications for many extra "
       "additions; the saving only pays off for large matrices.",
       phase="Analyse", title="7 instead of 8: a smaller exponent", dur=4.0)
best = max((C[i][j], i, j) for i in range(n) for j in range(n))
s.set(f"C{best[1]}_{best[2]}", style="chosen")
s.set("formula", text=f"Best connected: {origins[best[1]]} → {dests[best[2]]}, {best[0]} itineraries a day")
s.step(f"Done. <b>{origins[best[1]]} → {dests[best[2]]}</b> has the most choices: <b>{best[0]} two-leg itineraries</b> a day; "
       f"Kota Kinabalu and Kuching to Dhaka have just {C[2][0]}. Same answer as the triple loop, with 49 multiplications.",
       phase="Done", title="Itinerary table", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
