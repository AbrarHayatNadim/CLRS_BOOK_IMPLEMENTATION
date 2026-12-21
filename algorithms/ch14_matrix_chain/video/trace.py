"""Animation trace for matrix-chain multiplication, driven by the real implementation's hook.
Left: the upper-triangular table m[i, j] (cost) with s[i, j] (split) as the small line, 1-based as in CLRS.
Right: the six matrices of the pipeline and the parenthesisation being read back."""
import json
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from matrix_chain import Counter, dims, left_to_right_cost, load, matrix_chain_order, optimal_parens  # noqa: E402

stages = load(HERE.parent / "data" / "scoring_pipeline.csv")
p = dims(stages)
n = len(stages)
CW, CH, GX, GY = 112, 58, 10, 10
X0, Y0 = 120, 150
MX, MW, MH = 930, 190, 48


def cell(i, j):
    return f"m{i}_{j}"


def mat(t):
    return f"A{t}"


def fmt(v):
    return f"{v:,}"


s = Scene("Matrix-chain multiplication")
for t, st in enumerate(stages):
    s.box(mat(t), MX, 126 + t * (MH + 8), f"{st.name}  {st.rows}×{st.cols}", sub=st.role, w=MW, h=MH)
s.label("mt", MX + MW / 2, 112, "the pipeline (illustrative sizes)", size=14, anchor="middle", style="muted")
s.label("ord", MX + MW / 2, 520, "", size=19, anchor="middle", weight=800)
s.label("ordt", MX + MW / 2, 488, "", size=14, anchor="middle", style="muted")
for j in range(n):
    s.label(f"hj{j}", X0 + j * (CW + GX) + CW / 2, Y0 - 12, f"j = {j + 1}", size=15, anchor="middle", weight=700)
for i in range(n):
    s.label(f"hi{i}", X0 - 18, Y0 + i * (CH + GY) + CH / 2 + 5, f"i = {i + 1}", size=15, anchor="end", weight=700)
    for j in range(i, n):
        s.box(cell(i, j), X0 + j * (CW + GX), Y0 + i * (CH + GY), "", sub=f"m[{i + 1},{j + 1}]", w=CW, h=CH,
              style="muted")
s.label("chain", 470, 300, " · ".join(st.name for st in stages), size=40, anchor="middle", weight=800)
s.label("chain2", 470, 360, f"{comb(2 * n - 2, n - 1) // n} possible bracketings, all giving the same product", size=20, anchor="middle",
        style="muted")
grid = [f"hj{j}" for j in range(n)] + [f"hi{i}" for i in range(n)] + [cell(i, j) for i in range(n) for j in range(i, n)]
s.hide(*grid)
s.step(f"A fraud-scoring job multiplies a chain of <b>{n} matrices</b>. The product is the same in any order, but the "
       f"work is not: left to right costs <b>{fmt(left_to_right_cost(p))}</b> scalar multiplications.",
       phase="Problem", title="Order a chain of matrix products", dur=3.6, still=True)

s.show(*grid)
s.remove("chain", "chain2")
for i in range(n):
    s.set(cell(i, i), text="0", sub=f"A{i + 1} alone", style="done")
s.step("m[i, j] = fewest multiplications for Ai … Aj. A single matrix needs none, so the diagonal is 0. "
       "MATRIX-CHAIN-ORDER then fills longer chains, one diagonal at a time.",
       phase="Plan", title="MATRIX-CHAIN-ORDER: short chains first", dur=3.2)

cnt = Counter()
state = {"tries": []}


def reset():
    for i in range(n):
        for j in range(i, n):
            if s.el[cell(i, j)]["text"] != "":
                s.set(cell(i, j), style="default")
    for t in range(n):
        s.set(mat(t), style="default")


def highlight(i, j, k):
    reset()
    s.set(cell(i, j), style="active")
    if k is not None:
        s.set(cell(i, k), style="blue")
        s.set(cell(k + 1, j), style="blue")
        for t in range(i, k + 1):
            s.set(mat(t), style="blue")
        for t in range(k + 1, j + 1):
            s.set(mat(t), style="chosen")


def rng(a, b):
    return f"A{a + 1}" if a == b else (f"A{a + 1}A{b + 1}" if b == a + 1 else f"A{a + 1}…A{b + 1}")


def split_text(i, j, k):
    left, right = rng(i, k), rng(k + 1, j)
    return f"({left})({right})"


def hook(event, i, j, k, q, m, sarr):
    l = j - i + 1
    s.count(chain=l, checks=cnt.checks)
    if event == "try":
        state["tries"].append((k, q))
        if (i, j) == (0, 2):                      # one cell shown split by split
            highlight(i, j, k)
            best = min(v for _, v in state["tries"])
            s.set(cell(i, j), text=fmt(best), sub="best so far")
            verdict = "" if k == i else (f" Worse than {fmt(best)} from k = {i + 1}." if q > best else " Better.")
            s.step(f"Split <b>{split_text(i, j, k)}</b>: m[{i + 1},{k + 1}] + m[{k + 2},{j + 1}] + "
                   f"{p[i]}·{p[k + 1]}·{p[j + 1]} = {fmt(m[i][k])} + {fmt(m[k + 1][j])} + {fmt(p[i] * p[k + 1] * p[j + 1])} "
                   f"= <b>{fmt(q)}</b>.{verdict}", phase=f"Length {l}", title="m[1,3]: try every split point k",
                   dur=2.6, still=(k == 1))
        return
    # event == "set"
    tries, state["tries"] = state["tries"], []
    s.set(cell(i, j), text=fmt(q), sub=f"k = {k + 1}", style="done")
    last_in_diag = i == n - l
    if (i, j) == (0, 1):
        highlight(i, j, k)
        s.set(cell(i, j), text=fmt(q), sub=f"k = {k + 1}")
        s.step(f"Two matrices have one order: A1·A2 costs {p[0]}·{p[1]}·{p[2]} = <b>{fmt(q)}</b>. "
               f"Record the cost in m[1,2] and the split k = 1 in s[1,2].", phase="Length 2",
               title="Chains of length 2", dur=2.6)
    elif (i, j) == (0, 2):
        highlight(i, j, k)
        s.set(cell(i, j), text=fmt(q), sub=f"k = {k + 1}")
        worse = max(v for _, v in tries)
        s.step(f"Keep the cheaper split: <b>m[1,3] = {fmt(q)}</b> with s[1,3] = {k + 1}, instead of {fmt(worse)}.",
               dur=2.2)
    elif (i, j) == (0, n - 1):
        highlight(i, j, k)
        s.set(cell(i, j), text=fmt(q), sub=f"k = {k + 1}")
        others = ", ".join(fmt(v) for _, v in tries)
        s.step(f"The whole chain: the {len(tries)} splits cost {others}. The best is "
               f"<b>{split_text(i, j, k)}</b> for <b>{fmt(q)}</b>, reusing m[1,{k + 1}] and m[{k + 2},{n}].",
               phase=f"Length {l}", title=f"m[1,{n}]: the full chain", dur=3.4, still=True)
    elif last_in_diag:
        reset()
        for a in range(0, n - l + 1):
            s.set(cell(a, a + l - 1), style="chosen")
        if l == 2:
            cap = (f"The rest of the length-2 diagonal: each pair costs rows·inner·cols. "
                   f"A4·A5 is cheap ({fmt(m[3][4])}) because the inner size is only {p[4]}.")
        elif l == 3:
            cap = "The rest of the length-3 diagonal: each cell tries 2 splits and reuses length-2 answers."
        else:
            cap = (f"Length {l}: each cell tries {l - 1} splits, combining two shorter answers that are already final.")
        s.step(cap, phase=f"Length {l}", title=f"Fill the length-{l} diagonal", dur=2.4)
        reset()


m, sarr = matrix_chain_order(p, cnt, on_step=hook)
reset()
best = m[0][n - 1]
order = optimal_parens(sarr, 0, n - 1)

# ------------------------------------------------------------------ PRINT-OPTIMAL-PARENS
for i in range(n):
    for j in range(i, n):
        s.set(cell(i, j), style="default" if i != j else "muted")


def partial(i, j, open_ranges):
    """Parenthesisation where ranges in open_ranges are still unexpanded, shown as [Ai…Aj]."""
    if i == j:
        return f"A{i + 1}"
    if (i, j) in open_ranges:
        return f"[A{i + 1}…A{j + 1}]"
    k = sarr[i][j]
    return "(" + partial(i, k, open_ranges) + partial(k + 1, j, open_ranges) + ")"


splits = []


def collect(i, j):
    if i < j:
        splits.append((i, j))
        collect(i, sarr[i][j])
        collect(sarr[i][j] + 1, j)


collect(0, n - 1)
fi, fj = next((i, j) for i, j in reversed(splits) if j - i == 1)
first_pair = f"A{fi + 1}·A{fj + 1}"
groups = [splits[:1], splits[1:2], splits[2:]]
done = set()
s.set("ordt", text="PRINT-OPTIMAL-PARENS")
for g, group in enumerate(groups):
    for (i, j) in group:
        done.add((i, j))
        s.set(cell(i, j), style="active")
    pending = {r for r in splits if r not in done}
    s.set("ord", text=partial(0, n - 1, pending))
    if g == 0:
        cap = (f"Read the order back: s[1,{n}] = {sarr[0][n - 1] + 1}, so the last product is "
               f"<b>(A1…A{sarr[0][n - 1] + 1})·(A{sarr[0][n - 1] + 2}…A{n})</b>.")
    elif g == 1:
        (i, j), = group
        cap = f"Recurse left: s[{i + 1},{j + 1}] = {sarr[i][j] + 1} splits A{i + 1}…A{j + 1} after A{sarr[i][j] + 1}."
    else:
        cap = "The remaining cells " + ", ".join(f"s[{i + 1},{j + 1}] = {sarr[i][j] + 1}" for i, j in group) + \
              f" finish the plan: multiply {first_pair} first, then work outwards."
    s.step(cap, phase="Trace back", title="PRINT-OPTIMAL-PARENS reads s", dur=2.6)
    for (i, j) in group:
        s.set(cell(i, j), style="blue")

s.set(cell(0, n - 1), style="done")
s.set("ordt", text="cheapest order")
s.count(chain=n, checks=cnt.checks)
s.step(f"Compute <b>{order}</b>: <b>{fmt(best)}</b> scalar multiplications instead of {fmt(left_to_right_cost(p))}, "
       f"{left_to_right_cost(p) / best:.1f}× less work, found with {cnt.checks} split checks.",
       phase="Done", title="Cheapest multiplication order", dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
