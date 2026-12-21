"""Animation trace for MATRIX-MULTIPLY-RECURSIVE, driven by the real implementation's hook.
Orders A (left) x recipes B (middle) = ingredients C (right), each drawn as four 2 x 2 quadrants;
the strip below shows the 8 top-level recursive calls."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from matrix_multiply_recursive import CALLS, Stats, load_matrix, multiply  # noqa: E402

outlets, dishes, A = load_matrix(HERE.parent / "data" / "orders.csv")
_, ingr, B = load_matrix(HERE.parent / "data" / "recipes.csv")
n = 4
CW, CH, GAP, QG, Y0 = 64, 44, 5, 16, 150
GX = {"A": 120, "B": 500, "C": 890}


def cx(g, j):
    return GX[g] + j * (CW + GAP) + (QG if j >= 2 else 0)


def cy(i):
    return Y0 + i * (CH + GAP) + (QG if i >= 2 else 0)


def qname(g, qi, qj):
    return f"{g}{qi + 1}{qj + 1}"


s = Scene("Recursive matrix multiplication")
for g, title, rows, cols, M in (("A", "Orders A (portions)", outlets, dishes, A),
                                ("B", "Recipes B (units per portion)", dishes, ingr, B),
                                ("C", "Ingredients C = A × B", outlets, ingr, None)):
    s.label(f"t{g}", GX[g], Y0 - 46, title, size=16, weight=700)
    for j, c in enumerate(cols):
        s.label(f"c{g}{j}", cx(g, j) + CW / 2, Y0 - 10, c, size=13, weight=700, anchor="middle", style="muted")
    if g != "B":
        for i, r in enumerate(rows):
            s.label(f"r{g}{i}", GX[g] - 10, cy(i) + CH / 2 + 5, r, size=13, weight=700, anchor="end", style="muted")
    for i in range(n):
        for j in range(n):
            s.box(f"{g}{i}_{j}", cx(g, j), cy(i), "" if M is None else M[i][j], w=CW, h=CH,
                  style="muted" if M is None else None)
s.label("x", 461, cy(2) - 2, "×", size=30, weight=700, anchor="middle")
s.label("eq", 842, cy(2) - 2, "=", size=30, weight=700, anchor="middle")
s.label("lg", 120, 560, "NL nasi lemak · RC roti canai · MG mee goreng · TT teh tarik  |  1 unit = 100 g rice or flour, 1 egg, 100 ml milk",
        size=13, style="muted")
s.count(calls=0, multiplications=0)
s.step("A café chain's central kitchen has tomorrow's <b>orders</b> from 4 outlets and a <b>recipe</b> matrix. "
       "Orders × recipes = the <b>ingredients each outlet needs</b>.",
       phase="Problem", title="Plan ingredients for 4 outlets", dur=3.6, still=True)


def quad_rect(g, qi, qj):
    return f"q{g}{qi}{qj}"


for g in "ABC":
    for qi in range(2):
        for qj in range(2):
            x, y = cx(g, 2 * qj) - 5, cy(2 * qi) - 5
            s.rect(quad_rect(g, qi, qj), x, y, 2 * CW + GAP + 10, 2 * CH + GAP + 10, style="muted")
s.step("Divide: split every matrix into four <b>2 × 2 quadrants</b>. With <i>index calculation</i> a quadrant is just "
       "a row and column offset into the same array: no copying, Θ(1) work.",
       phase="Divide", title="Partition by index calculation", dur=3.4)

SW = 128
for k, ((ci, cj), (ai, aj), (bi, bj)) in enumerate(CALLS):
    s.box(f"call{k}", row_x(8, k, SW), 420, f"{qname('A', ai, aj)}·{qname('B', bi, bj)}",
          sub=f"{qname('C', ci, cj)} +=", w=SW, h=58)
s.label("strip", row_x(8, 0, SW), 408, "The 8 recursive calls on 2 × 2 quadrants (each makes 8 more calls on 1 × 1)",
        size=14, weight=700, style="blue")
s.step("Conquer: <b>C11 = A11·B11 + A12·B21</b>, and likewise for C12, C21, C22. That is 8 products of half-size "
       "matrices, each a recursive call that adds into its quadrant of C.",
       phase="Divide", title="Eight half-size products", dur=3.6, still=True)

events = []
st = Stats()
need = multiply(A, B, st, on_step=lambda *e: events.append(e))

# group the run by top-level call (depth 1)
groups, cur = [], None
for e in events:
    if e[0] == "call" and e[1] == 1:
        cur = {"calls": 1, "mults": []}
        groups.append(cur)
    elif cur is not None:
        if e[0] == "call":
            cur["calls"] += 1
        else:
            cur["mults"].append(e)

Cv = [[0] * n for _ in range(n)]
calls, mults = 1, 0


def reset():
    for g in "AB":
        for i in range(n):
            for j in range(n):
                s.set(f"{g}{i}_{j}", style="default")
    for g in "ABC":
        for qi in range(2):
            for qj in range(2):
                s.set(quad_rect(g, qi, qj), style="muted")


def mark(k):
    (ci, cj), (ai, aj), (bi, bj) = CALLS[k]
    reset()
    s.set(quad_rect("A", ai, aj), style="blue")
    s.set(quad_rect("B", bi, bj), style="blue")
    s.set(quad_rect("C", ci, cj), style="active")
    s.set(f"call{k}", style="active")


for k, grp in enumerate(groups):
    (ci, cj), (ai, aj), (bi, bj) = CALLS[k]
    mark(k)
    calls += grp["calls"]
    if k == 0:
        # show the first leaf in detail, then the rest of this call
        i, j, kk, val = grp["mults"][0][1:]
        s.set(f"A{i}_{kk}", style="active")
        s.set(f"B{kk}_{j}", style="active")
        Cv[i][j] = val
        s.set(f"C{i}_{j}", text=val, style="chosen")
        s.count(calls=1 + 2, multiplications=1)
        s.step(f"Recursing once more reaches 1 × 1 matrices, the base case: <b>c += a · b</b>. KLCC's 40 nasi lemak × "
               f"2 units of rice = <b>{val}</b>.", phase="Call 1", title="Recurse down to the base case", dur=3.4)
        for e in grp["mults"][1:]:
            Cv[e[1]][e[2]] = e[4]
        for i in range(2):
            for j in range(2):
                s.set(f"C{i}_{j}", text=Cv[i][j], style="chosen")
        reset(); mark(k)
        s.count(calls=calls, multiplications=8)
        s.step(f"Call 1 finishes its 8 base cases: C11 now holds <b>A11·B11</b>, the KLCC and PJ needs from "
               f"nasi lemak and roti canai only.", dur=3.2)
        s.set("call0", style="done")
        continue
    for e in grp["mults"]:
        Cv[e[1]][e[2]] = e[4]
    done_mults = 8 * (k + 1)
    for i in range(2):
        for j in range(2):
            s.set(f"C{ci * 2 + i}_{cj * 2 + j}", text=Cv[ci * 2 + i][cj * 2 + j], style="chosen")
    s.count(calls=calls, multiplications=done_mults)
    if k == 1:
        s.step(f"Call 2 adds <b>A12·B21</b> (mee goreng and teh tarik) into the same quadrant. "
               f"C11 is now final: KLCC needs {Cv[0][0]} rice and {Cv[0][1]} flour units.",
               phase="Call 2", title="Add the second product into C11", dur=3.6, still=True)
    elif k % 2 == 0:
        s.step(f"Call {k + 1}: {qname('C', ci, cj)} += {qname('A', ai, aj)}·{qname('B', bi, bj)}, "
               f"the first half of quadrant {qname('C', ci, cj)}.", phase=f"Call {k + 1}",
               title="Same pattern for the other quadrants", dur=2.2)
    else:
        s.step(f"Call {k + 1}: {qname('C', ci, cj)} += {qname('A', ai, aj)}·{qname('B', bi, bj)} completes quadrant "
               f"<b>{qname('C', ci, cj)}</b>.", phase=f"Call {k + 1}", dur=2.4)
    for i in range(2):
        for j in range(2):
            s.set(f"C{ci * 2 + i}_{cj * 2 + j}", style="done" if k % 2 else "chosen")
    s.set(f"call{k}", style="done")

reset()
s.count(calls=st.calls, multiplications=st.multiplications)
s.set("strip", text=f"Calls: 1 at n = 4, 8 at n = 2, 64 at n = 1  =  {st.calls}")
s.step(f"The recurrence is <b>T(n) = 8T(n/2) + Θ(1) = Θ(n³)</b>: {st.multiplications} scalar multiplications, the "
       "same as three nested loops. The gain is locality: each block fits in fast memory.",
       phase="Analyse", title="Same n³ work, better locality", dur=4.0)

tot = [sum(c) for c in zip(*need)]
for i in range(n):
    for j in range(n):
        s.set(f"C{i}_{j}", style="done")
for k in range(8):
    s.hide(f"call{k}")
s.hide("strip")
s.label("totl", GX["C"] - 10, 432, "TOTAL", size=13, weight=700, anchor="end")
for j in range(n):
    s.box(f"tot{j}", cx("C", j), 405, tot[j], w=CW, h=CH, style="chosen")
s.step(f"Done. The kitchen preps <b>{tot[0]} rice, {tot[1]} flour, {tot[2]} eggs, {tot[3]} milk</b> units; GTN, a "
       f"roti canai favourite, needs the most flour ({need[2][1]}).",
       phase="Done", title="Ingredient plan ready", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
