"""Animation trace for GREEDY-SET-COVER, driven by the real implementation's hook.
Rows: distributors; columns: the 12 parts; a cell shows the part when the distributor stocks it."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from greedy_set_cover import greedy_set_cover, harmonic, load, optimal_set_cover  # noqa: E402

names, F, parts = load(HERE.parent / "data" / "suppliers.csv")
X = set(parts)
m, p = len(F), len(parts)
X0, CW, GAP = 290, 62, 6
HY, RY0, RH, RS = 104, 170, 46, 56
GX = X0 + p * (CW + GAP) + 14


def cx(j):
    return X0 + j * (CW + GAP)


def ry(k):
    return RY0 + k * RS


s = Scene("Greedy set cover")
for j, part in enumerate(parts):
    s.box(f"h{j}", cx(j), HY, part, w=CW, h=48, style="red")
for k in range(m):
    s.rect(f"row{k}", X0 - 270, ry(k) - 5, GX + 110 - (X0 - 270), RH + 10, style="muted")
    s.hide(f"row{k}")
    s.label(f"n{k}", X0 - 14, ry(k) + 29, names[k], size=15, weight=700, anchor="end")
    for j, part in enumerate(parts):
        if part in F[k]:
            s.box(f"c{k}_{j}", cx(j), ry(k), part, w=CW, h=RH)
s.label("lgain", GX + 50, HY + 30, "new parts", size=13, weight=700, anchor="middle", style="muted")
s.count(suppliers=0, uncovered=p)
s.step(f"A Penang electronics assembler needs <b>{p} component types</b> (top row, red = not yet sourced). "
       f"{m} distributors stock overlapping ranges. Which <b>fewest distributors</b> cover every part?",
       phase="Problem", title="Source every part from the fewest distributors", dur=4.4, still=True)
s.step("This is <i>set cover</i>, NP-hard in general. GREEDY-SET-COVER repeatedly takes the distributor that "
       "stocks the <b>most parts still missing</b>, and is never worse than H(largest catalogue) times the optimum.",
       phase="Plan", title="GREEDY-SET-COVER: most new parts first", dur=4.0)

chosen = []


def hook(event, i, gains, U):
    r = len(chosen) + 1
    for k in range(m):
        if k in chosen:
            s.box(f"g{k}", GX, ry(k), "ordered", w=100, h=RH, style="done")
        else:
            s.box(f"g{k}", GX, ry(k), f"+{gains[k]}", w=100, h=RH,
                  style="active" if k == i else ("muted" if gains[k] == 0 else "default"))
    ties = [names[k] for k in range(m) if gains[k] == gains[i] and k != i and k not in chosen]
    s.show(f"row{i}")
    s.set(f"row{i}", style="blue")
    for j, part in enumerate(parts):
        if part in F[i]:
            s.set(f"c{i}_{j}", style="active" if part in U else "muted")
    tie_txt = f" {', '.join(ties)} also adds {gains[i]}, but {names[i]} is listed first." if ties else ""
    s.step(f"Round {r}: count each distributor's parts that are <b>still missing</b>. "
           f"<b>{names[i]}</b> adds the most: <b>{gains[i]}</b>.{tie_txt}",
           phase=f"Round {r}", title=f"Round {r}: who adds the most missing parts?", dur=3.8 if r < 3 else 3.2,
           still=(r == 2))
    chosen.append(i)
    newly = F[i] & U
    for j, part in enumerate(parts):
        if part in newly:
            s.set(f"h{j}", style="done")
            for k in range(m):
                if part in F[k]:
                    s.set(f"c{k}_{j}", style="chosen" if k == i else "muted")
    s.set(f"row{i}", style="done")
    s.set(f"g{i}", style="done", text="ordered")
    left = len(U - F[i])
    s.count(suppliers=len(chosen), uncovered=left)
    s.step(f"Order from <b>{names[i]}</b>: {', '.join(x for x in parts if x in newly)} are now sourced (green). "
           + (f"<b>{left}</b> part{'s' if left != 1 else ''} still missing; other cells for sourced parts fade."
              if left else "Every part is now sourced."), dur=3.4)
    for j, part in enumerate(parts):
        if part in F[i] and s.el[f"c{i}_{j}"]["style"] == "chosen":
            s.set(f"c{i}_{j}", style="done")


C = greedy_set_cover(X, F, on_step=hook)
opt = optimal_set_cover(X, F)
d = max(len(S) for S in F)
H = harmonic(d)
s.step(f"Greedy needs <b>{len(C)} distributors</b>. Its first pick looked best (7 parts) but split the catalogue in a "
       f"way that later forced two more orders.", phase="Greedy result", title=f"Greedy: {len(C)} distributors", dur=3.4)

for k in range(m):
    s.remove(f"g{k}")
    if k in opt:
        s.show(f"row{k}")
        s.set(f"row{k}", style="blue")
    else:
        s.hide(f"row{k}")
    for j, part in enumerate(parts):
        if part in F[k]:
            s.set(f"c{k}_{j}", style="blue" if k in opt else "muted")
s.remove("lgain")
s.counters.clear()
s.count(greedy=len(C), optimum=len(opt), ratio=f"{len(C) / len(opt):.2f}")
s.step(f"Brute force over all 2^{m} = {2 ** m} groups of distributors finds the optimum: "
       f"<b>{' + '.join(names[k] for k in opt)}</b>, just {len(opt)} orders that cover all {p} parts exactly once.",
       phase="Exact check", title=f"Brute-force optimum: {len(opt)} distributors", dur=4.2, still=True)

for k in range(m):
    if k in C:
        s.show(f"row{k}")
        s.set(f"row{k}", style="done")
    else:
        s.hide(f"row{k}")
    for j, part in enumerate(parts):
        if part in F[k]:
            s.set(f"c{k}_{j}", style="muted")
for k in C:
    for j, part in enumerate(parts):
        if part in F[k]:
            s.set(f"c{k}_{j}", style="done")
s.count(greedy=len(C), optimum=len(opt), ratio=f"{len(C) / len(opt):.2f}", bound=f"{float(H):.2f}")
s.step(f"Greedy: <b>{len(C)}</b> distributors vs optimum {len(opt)}, ratio <b>{len(C) / len(opt):.2f}</b>, within the "
       f"guarantee H({d}) = 1 + 1/2 + … + 1/{d} ≈ <b>{float(H):.2f}</b>. Each round costs O(|X|·|F|) with plain sets.",
       phase="Done", title=f"{len(C)} distributors, {len(C) / len(opt):.2f}× the optimum", dur=4.8, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
