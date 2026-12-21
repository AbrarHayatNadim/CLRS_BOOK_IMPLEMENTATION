"""Animation trace for APSP by repeated squaring (FASTER-APSP), driven by the real implementation's hook.
Left: the road graph. Right: the matrix L^(r) as a grid of boxes."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from apsp_repeated_squaring import INF, Stats, faster_apsp, load  # noqa: E402

g = load(HERE.parent / "data" / "travel_minutes.csv")
N = g.names
n = len(N)
W = g.weight_matrix()
POS = {"KL": (430, 150), "PJ": (270, 250), "SA": (200, 430), "KLG": (70, 300), "PTJ": (480, 440)}
FULL = {"KL": "Kuala Lumpur", "PJ": "Petaling Jaya", "SA": "Shah Alam", "KLG": "Klang", "PTJ": "Putrajaya"}
CW, CH, GAP = 84, 54, 6
GX, GY = 720, 150


def cx(j):
    return GX + j * (CW + GAP)


def cy(i):
    return GY + i * (CH + GAP)


def t(x):
    return "∞" if x >= INF else str(x)


def eid(u, v):
    return f"e{u}_{v}"


# --- record the real run --------------------------------------------------------------
events = []
st = Stats()
D = faster_apsp(W, st, on_step=lambda ev, info: events.append((ev, dict(info, L=[r[:] for r in info.get("L", [])]))))
mats = [(info["r"], info["L"]) for ev, info in events if ev == "matrix"]          # L^(1), L^(2), L^(4)
cells = {}                                                                          # (r, i, j) -> info
r_next = iter([2, 4])
cur = None
for ev, info in events:
    if ev == "matrix" and info["r"] == 1:
        cur = next(r_next)
    elif ev == "matrix":
        cur = next(r_next, None)
    else:
        cells[(cur, info["i"], info["j"])] = info

s = Scene("APSP by repeated squaring")
pairs = {(u, v) for u, v, _ in g.edges}
for name in N:
    s.node(name, *POS[name], name, r=30)
for u, v, w in g.edges:
    s.edge(eid(u, v), N[u], N[v], label=str(w), directed=True, bend=22 if (v, u) in pairs else 0)
s.label("lg", 40, 530, "KL Kuala Lumpur · PJ Petaling Jaya · SA Shah Alam", size=13, style="muted")
s.label("lg2", 40, 552, "KLG Klang · PTJ Putrajaya", size=13, style="muted")
s.step("A commuter app needs the <b>fastest peak-hour travel time between every pair</b> of 5 Klang Valley towns. "
       "Arrows are direct roads with minutes; times differ by direction because of rush-hour traffic.",
       phase="Problem", title="Travel-time table for the Klang Valley", dur=3.6, still=True)

s.label("mt", GX - 70, GY - 46, "L(1) = W: direct roads only", size=17, weight=700)
for j, name in enumerate(N):
    s.label(f"ch{j}", cx(j) + CW / 2, GY - 12, name, size=14, weight=700, anchor="middle", style="muted")
    s.label(f"rh{j}", GX - 14, cy(j) + CH / 2 + 5, name, size=14, weight=700, anchor="end", style="muted")
for i in range(n):
    for j in range(n):
        s.box(f"m{i}_{j}", cx(j), cy(i), t(W[i][j]), w=CW, h=CH, style="muted" if W[i][j] >= INF else None)
s.label("note", GX - 70, 500, "row = from, column = to;  ∞ = no road of that length yet", size=15, style="blue")
s.count(products=0, steps=0)
s.step("Start with <b>L(1) = W</b>: the best trip using at most 1 road. 0 on the diagonal, the road's minutes where "
       "a direct road exists, and ∞ everywhere else.", phase="L(1)", title="L(r): best trip using at most r roads", dur=3.2)

s.set("note", text="EXTEND: L'[i][j] = min over k of  L[i][k] + L[k][j]")
s.step("Repeated squaring combines two trips: from i to some middle town k, then from k to j. "
       "Taking the best k for every pair is a <b>min-plus matrix product</b> (like matrix multiplication with + and min).",
       phase="Idea", title="Square the matrix: join two shorter trips", dur=3.4)


def clear_hl():
    for i in range(n):
        for j in range(n):
            s.set(f"m{i}_{j}", style="muted" if s.el[f"m{i}_{j}"]["text"] == "∞" else "default")
    for u, v, _ in g.edges:
        s.set(eid(u, v), style="default")
    for name in N:
        s.set(name, style="default")


def explain(r, L, i, j, still=False, extra=""):
    info = cells[(r, i, j)]
    clear_hl()
    for k in range(n):
        s.set(f"m{i}_{k}", style="blue")
        s.set(f"m{k}_{j}", style="blue")
    s.set(f"m{i}_{j}", style="active")
    terms = []
    for k in range(n):
        a, b = L[i][k], L[k][j]
        terms.append(f"{N[k]}: {t(a)}+{t(b)}" + ("" if a >= INF or b >= INF else f"={a + b}"))
    s.set("note", text="   |   ".join(terms[:3]))
    s.label("note2", GX - 70, 526, "   |   ".join(terms[3:]), size=15, style="blue")
    k = info["k"]
    s.set(N[i], style="active")
    s.set(N[j], style="active")
    s.set(N[k], style="blue")
    show_path(r, i, j)
    s.step(f"Row <i>{N[i]}</i> (blue) times column <i>{N[j]}</i> (blue): try every middle town k. "
           f"Best: via <b>{N[k]}</b>, {L[i][k]} + {L[k][j]} = <b>{info['value']} min</b>.{extra}", phase=f"L({r}) = L({r // 2})·L({r // 2})",
           title=f"Computing L({r}): best trips with at most {r} roads", dur=3.2, still=still)
    s.set(f"m{i}_{j}", text=t(info["value"]), style="chosen")
    return info


def path_edges(r, i, j):
    """Expand the best k choices recorded in the run into a list of road edges."""
    if i == j:
        return []
    if r == 1:
        return [(i, j)]
    k = cells[(r, i, j)]["k"]
    if k == i or k == j:
        return path_edges(r // 2, i, j)
    return path_edges(r // 2, i, k) + path_edges(r // 2, k, j)


def show_path(r, i, j):
    for u, v in path_edges(r, i, j):
        s.set(eid(u, v), style="active")


# --- L(2) -------------------------------------------------------------------------------------
L1 = mats[0][1]
s.set("mt", text="Computing L(2) = L(1) · L(1)")
s.count(products=0, steps=(0 * n + 2 + 1) * n)
info = explain(2, L1, 0, 2)                                 # KL -> SA
show_path(2, 0, 2)
s.step(f"KL → PJ → SA: 20 + 18 = <b>{info['value']} min</b>. Each entry costs n = {n} additions, "
       f"so one product costs n³ = {n ** 3}.", dur=2.8)
s.count(products=0, steps=(3 * n + 1 + 1) * n)
info = explain(2, L1, 3, 1, still=True)                     # KLG -> PJ
show_path(2, 3, 1)
s.step(f"KLG has no direct road to PJ, but KLG → SA → PJ takes 17 + 22 = <b>{info['value']} min</b>. "
       f"∞ becomes {info['value']}.", dur=2.8)
L2 = mats[1][1]
clear_hl()
s.set("note", text="Changed cells (orange) gained a 2-road trip")
s.remove("note2")
for i in range(n):
    for j in range(n):
        s.set(f"m{i}_{j}", text=t(L2[i][j]))
        if L2[i][j] != L1[i][j]:
            s.set(f"m{i}_{j}", style="chosen")
s.set("mt", text="L(2): best trip using at most 2 roads")
s.count(products=1, steps=n ** 3)
changed = sum(L2[i][j] != L1[i][j] for i in range(n) for j in range(n))
s.step(f"The other {n * n - 2} entries are filled the same way. <b>{changed} pairs</b> improved: they are reachable with 2 roads. "
       f"Some are still ∞, they need 3 or 4 roads.", phase="L(2) done", dur=3.2)

# --- L(4) -------------------------------------------------------------------------------------
s.set("mt", text="Computing L(4) = L(2) · L(2)")
s.count(products=1, steps=n ** 3 + (0 * n + 3 + 1) * n)
info = explain(4, L2, 0, 3)                                 # KL -> KLG
k = info["k"]
s.step(f"KL → {N[k]} ({L2[0][k]}) then {N[k]} → KLG ({L2[k][3]}): <b>{info['value']} min</b>, "
       f"a {len(path_edges(4, 0, 3))}-road trip that L(2) could not see.",
       dur=2.6)
s.count(products=1, steps=n ** 3 + (3 * n + 4 + 1) * n)
info = explain(4, L2, 3, 4, still=True,
               extra=" Two 2-road trips glue together into one 4-road trip.")   # KLG -> PTJ
show_path(4, 3, 4)
s.step(f"KLG → SA → PJ (39) then PJ → KL → PTJ (60): <b>{info['value']} min</b>, the longest trip in the table. "
       f"Squaring jumped from 2 roads straight to 4, skipping L(3).", dur=3.4)
L4 = mats[2][1]
clear_hl()
s.remove("note2")
for i in range(n):
    for j in range(n):
        s.set(f"m{i}_{j}", text=t(L4[i][j]), style="chosen" if L4[i][j] != L2[i][j] else "done")
s.set("mt", text="L(4): best trips with at most 4 roads")
s.set("note", text="Changed cells (orange) needed 3 or 4 roads")
s.count(products=st.products, steps=st.steps)
s.step(f"With 5 towns a shortest trip never needs more than n − 1 = <b>4 roads</b>, so L(4) is final and the loop stops "
       f"(r = 4 ≥ n − 1).", phase="L(4) done", dur=3.0)

for i in range(n):
    for j in range(n):
        s.set(f"m{i}_{j}", style="done")
s.set("mt", text="Final travel-time table (minutes)")
s.set("note", text="SLOW-APSP: 3 products, 375 steps;  FASTER: 2 products, 250")
s.step(f"Done: every pair's fastest time, e.g. KL → KLG <b>{D[0][3]} min</b>, KLG → PTJ <b>{D[3][4]} min</b>. "
       f"FASTER-APSP needed <b>{st.products} products</b> instead of 3: Θ(n³ lg n) instead of Θ(n⁴).",
       phase="Done", title="All-pairs travel times", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
