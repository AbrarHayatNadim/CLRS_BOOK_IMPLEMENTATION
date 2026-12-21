"""Animation trace for parallel matrix multiplication on the 4 x 4 portfolio-risk example. The loop phase uses
the real P-MATRIX-MULTIPLY hook (partial sums after each k); the recursive phase uses the real
P-MATRIX-MULTIPLY-RECURSIVE hook ('spawn' and 'add' events) and its returned work and span."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from parallel_matrix_multiply import (load, loop_cost, p_matrix_multiply, p_matrix_multiply_recursive,  # noqa: E402
                                      portfolio_variances, recursive_cost)

d = load(HERE.parent / "data" / "portfolio_risk.json")
S, Wt, short, ports = d["covariance"], d["weights"], d["short"], d["portfolios"]
n = len(S)
CH, GAP, Y0 = 46, 6, 168
GRID = {"A": (40, 64), "B": (402, 64), "C": (764, 78)}         # left x, cell width


def cx(g, j, split):
    x0, w = GRID[g]
    return x0 + j * (w + GAP) + (30 if split and j >= 2 else 0)


def cy(i, split):
    return Y0 + i * (CH + GAP) + (30 if split and i >= 2 else 0)


def place(split):
    for g in "ABC":
        for i in range(n):
            for j in range(n):
                s.set(f"{g}{i}{j}", x=cx(g, j, split), y=cy(i, split))


s = Scene("Parallel matrix multiplication")
for i in range(n):
    for j in range(n):
        s.box(f"A{i}{j}", cx("A", j, False), cy(i, False), S[i][j], w=64, h=CH)
        s.box(f"B{i}{j}", cx("B", j, False), cy(i, False), Wt[i][j], w=64, h=CH)
        s.box(f"C{i}{j}", cx("C", j, False), cy(i, False), "", w=78, h=CH, style="muted")
titles = {"A": "Σ covariance (%²)", "B": "W portfolio weights (%)", "C": "C = Σ · W"}
for g in "ABC":
    x0, w = GRID[g]
    s.label(f"t{g}", x0, 120, titles[g], size=17, weight=800)
    for j in range(n):
        s.label(f"h{g}{j}", cx(g, j, False) + w / 2, 156, (short if g == "A" else ports)[j][:5], size=12,
                anchor="middle", style="muted", weight=700)
s.label("x1", 373, 260, "×", size=30, anchor="middle", weight=800)
s.label("x2", 735, 260, "=", size=30, anchor="middle", weight=800)
s.label("rows", 40, 420, "Rows of Σ and W: " + ", ".join(d["assets"]) + ". Columns of W: model portfolios.",
        size=15, style="muted", weight=600)
s.step("A risk engine needs each model portfolio's variance wᵀΣw. The heavy step is the matrix product "
       "<b>C = Σ·W</b>: covariance of 4 asset classes times the weights of 4 portfolios.",
       phase="Problem", title="Portfolio risk: multiply covariance by weights", dur=4.6, still=True)

# ---------------------------------------------------------------- phase 1: parallel loops
partial = [[[0] * n for _ in range(n)] for _ in range(n)]          # partial[k][i][j] after step k
C = [[0] * n for _ in range(n)]


def loop_hook(i, j, k):
    partial[k][i][j] = C[i][j]


w1, s1 = p_matrix_multiply(S, Wt, C, on_step=loop_hook)
for i in range(n):
    for j in range(n):
        s.set(f"C{i}{j}", text="0", style="active")
s.hide("rows")
s.count(span=2 * math.ceil(math.log2(n)))
s.step("P-MATRIX-MULTIPLY: <b>parallel for</b> i and <b>parallel for</b> j. The 16 cells are independent, so all "
       "start at once; spawning them by recursive halving costs 2·⌈lg 4⌉ = 4 span.",
       phase="Parallel loops", title="P-MATRIX-MULTIPLY: 16 cells at once", dur=3.4)
for k in range(n):
    for i in range(n):
        for j in range(n):
            s.set(f"A{i}{j}", style="blue" if j == k else "default")
            s.set(f"B{i}{j}", style="blue" if i == k else "default")
            s.set(f"C{i}{j}", text=str(partial[k][i][j]), style="active")
    s.count(span=2 * math.ceil(math.log2(n)) + k + 1)
    if k == 0:
        cap = ("Each cell runs its own <b>serial</b> k-loop. Step 1: every cell adds σ_i1·w_1j (column 1 of Σ, "
               "row 1 of W, blue) in the same time step.")
    else:
        cap = f"Step {k + 1}: every cell adds σ_i{k + 1}·w_{k + 1}j. The k-loop cannot be parallel: all {n} steps write the same cell."
    s.step(cap, dur=3.0 if k < 2 else 2.2, still=(k == 1))
for g in "AB":
    for i in range(n):
        for j in range(n):
            s.set(f"{g}{i}{j}", style="default")
for i in range(n):
    for j in range(n):
        s.set(f"C{i}{j}", style="done")
s.count(work=w1, span=s1)
s.step(f"Done in span <b>{s1}</b> = n + 2⌈lg n⌉ with work {w1} = n³ + n² − 1. For large n the serial k-loop dominates: "
       "span Θ(n).", dur=3.4)

# ---------------------------------------------------------------- phase 2: recursive
s.counters = {}
for i in range(n):
    for j in range(n):
        s.set(f"C{i}{j}", text="0", style="muted", sub=None)
s.hide(*[f"h{g}{j}" for g in "ABC" for j in range(n)])
place(True)
for g in "ABC":
    x0, w = GRID[g]
    for qi in range(2):
        for qj in range(2):
            s.rect(f"q{g}{qi}{qj}", cx(g, 2 * qj, True) - 6, cy(2 * qi, True) - 24, 2 * w + GAP + 12, 2 * CH + GAP + 30,
                   style="muted", label=f"{'ΣWC'['ABC'.index(g)]}{qi + 1}{qj + 1}")
s.step("P-MATRIX-MULTIPLY-RECURSIVE splits every matrix into four 2 × 2 blocks: C11 = Σ11·W11 + Σ12·W21, and so on.",
       phase="Divide", title="P-MATRIX-MULTIPLY-RECURSIVE: split into blocks", dur=3.0)

C2 = [[0] * n for _ in range(n)]
spawns = []


def rec_hook(event, size, depth, info):
    if event == "spawn":
        spawns.append(info)


cost2 = p_matrix_multiply_recursive(S, Wt, C2, on_step=rec_hook)
lines_c = [f"C{i + 1}{j + 1} += Σ{i + 1}{kk + 1} · W{kk + 1}{j + 1}" for tag, i, j, kk in spawns if tag == "C"]
lines_d = [f"D{i + 1}{j + 1} += Σ{i + 1}{kk + 1} · W{kk + 1}{j + 1}" for tag, i, j, kk in spawns if tag == "D"]
s.label("hc", 60, 450, "spawn 4 products into C", size=15, weight=800, style="blue")
s.label("hd", 660, 450, "spawn 4 products into temporary D", size=15, weight=800, style="red")
for k, (lc, ld) in enumerate(zip(lines_c, lines_d)):
    s.label(f"lc{k}", 60 + 280 * (k % 2), 482 + 30 * (k // 2), lc, size=16, weight=700)
    s.label(f"ld{k}", 660 + 280 * (k % 2), 482 + 30 * (k // 2), ld, size=16, weight=700)
for qi in range(2):
    s.set(f"qA{qi}0", style="blue")
    s.set(f"qA{qi}1", style="red")
    s.set(f"qB0{qi}", style="blue")
    s.set(f"qB1{qi}", style="red")
part_c = [[sum(S[i][k] * Wt[k][j] for k in range(2)) for j in range(n)] for i in range(n)]
part_d = [[sum(S[i][k] * Wt[k][j] for k in range(2, 4)) for j in range(n)] for i in range(n)]
for i in range(n):
    for j in range(n):
        s.set(f"C{i}{j}", text=str(part_c[i][j]), sub=f"D: {part_d[i][j]}", style="active")
s.step("All <b>8 half-size products run in parallel</b> (each recursively the same way). The left blocks of Σ with the top "
       "blocks of W go into C; the others go into a temporary D, so no two products write the same cell.",
       phase="Spawn 8", title="Spawn 8 block products in parallel", dur=4.4, still=True)
for i in range(n):
    for j in range(n):
        s.set(f"C{i}{j}", text=str(C2[i][j]), sub=None, style="done")
for g in "ABC":
    for qi in range(2):
        for qj in range(2):
            s.set(f"q{g}{qi}{qj}", style="muted")
s.count(work=cost2[0], span=cost2[1])
s.step(f"<b>sync</b>, then a parallel for adds D into C (span 2⌈lg n⌉ + 1). Same answer; work {cost2[0]}, span "
       f"{cost2[1]}: more overhead than the loops at n = 4.", phase="Sync and add", title="Sync, then add D into C", dur=3.6)

# ---------------------------------------------------------------- scaling table
ids = [f"{g}{i}{j}" for g in "ABC" for i in range(n) for j in range(n)]
s.hide(*ids, *[f"q{g}{a}{b}" for g in "ABC" for a in range(2) for b in range(2)], "tA", "tB", "tC", "x1", "x2",
       "hc", "hd", *[f"lc{k}" for k in range(4)], *[f"ld{k}" for k in range(4)])
s.counters = {}
sizes = d["scaling_sizes"]
BW = 150
for name, y in (("matrix n", 170), ("loops span", 250), ("recursive span", 330)):
    s.label(f"tl{y}", 30, y + 38, name, size=16, weight=800, style="muted")
for k, m in enumerate(sizes):
    x = row_x(len(sizes), k, BW, gap=12, x0=200)
    (lw, ls), (rw, rs) = loop_cost(m), recursive_cost(m)
    s.box(f"n{k}", x, 170, f"{m:,}", w=BW, h=60, style="blue")
    s.box(f"ls{k}", x, 250, f"{ls:,}", w=BW, h=60, style="done" if ls <= rs else "red")
    s.box(f"rs{k}", x, 330, f"{rs:,}", w=BW, h=60, style="done" if rs < ls else "red")
s.label("tnote", 640, 440, "span = time on unlimited cores (unit-cost model); green = smaller span", size=17,
        anchor="middle", weight=700)
s.label("tnote2", 640, 475, "work is Θ(n³) for both", size=16, anchor="middle", style="muted", weight=600)
s.step("Production matrices are much larger. The loop span grows like <b>n</b>, the recursive span like "
       "<b>lg² n</b>: from n = 256 recursion wins, and at n = 4096 its span is 373 against 4,120.",
       phase="Scaling", title="Span as the matrices grow", dur=4.4, still=True)

# ---------------------------------------------------------------- answer
s.hide(*[f"{p}{k}" for p in ("n", "ls", "rs") for k in range(len(sizes))], "tnote", "tnote2",
       *[f"tl{y}" for y in (170, 250, 330)])
var = portfolio_variances(S, Wt, C)
for j, (name, v) in enumerate(zip(ports, var)):
    x = row_x(n, j, 220, gap=30)
    s.box(f"pv{j}", x, 200, f"{math.sqrt(v / 10000):.2f}%", sub=f"{name}: variance {v / 10000:.2f}", w=220, h=100,
          style="done")
s.label("pvh", 640, 170, "Annual volatility √(wᵀΣw) of each model portfolio", size=19, anchor="middle", weight=800)
s.label("sph", 640, 400, "Which parallel algorithm? Span (time on unlimited cores)", size=19, anchor="middle", weight=800)
for j, (txt, sub, st) in enumerate([(s1, "loops, n = 4", "done"), (cost2[1], "recursive, n = 4", "red"),
                                    (loop_cost(4096)[1], "loops, n = 4096", "red"),
                                    (recursive_cost(4096)[1], "recursive, n = 4096", "done")]):
    s.box(f"sp{j}", row_x(4, j, 220, gap=30), 430, f"{txt:,}", sub=sub, w=220, h=90, style=st)
s.step("Each variance is wⱼᵀ(Σwⱼ), read off C = Σ·W. Growth is the riskiest at <b>12.52%</b>, Cautious the safest at "
       "<b>5.47%</b>. Both algorithms give the same C; loops suit small matrices, recursion large ones.",
       phase="Done", title="Portfolio volatilities", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
