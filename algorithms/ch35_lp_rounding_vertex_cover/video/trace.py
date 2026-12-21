"""Animation trace for APPROX-MIN-WEIGHT-VC (LP rounding), driven by the real implementation's hook.
Edge labels show the dual edge prices y(e) after each simplex pivot; the info line by each junction shows
how much its segments pay against its station cost, then the LP value x̄(v)."""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from lp_rounding_vertex_cover import approx_min_weight_vc, fmt, load, optimal_weighted_cover  # noqa: E402

D = HERE.parent / "data"
net = load(D / "junctions.csv", D / "pipe_segments.csv")
N, W, E = net.names, net.weights, net.edges
n, m = len(N), len(E)
POS = {"TPL": (330, 150), "MKT": (330, 480), "HOS": (500, 315), "PMP": (760, 315), "RSV": (140, 315),
       "SCH": (960, 200), "IND": (960, 440)}
INFO = {"TPL": (330, 106, "middle"), "MKT": (330, 535, "middle"), "HOS": (516, 368, "start"), "PMP": (760, 374, "middle"),
        "RSV": (140, 370, "middle"), "SCH": (960, 156, "middle"), "IND": (960, 494, "middle")}
FULL = {"TPL": "Treatment plant outlet", "HOS": "Hospital main", "MKT": "Market junction", "PMP": "Pump station",
        "SCH": "School branch", "IND": "Industrial park", "RSV": "Service reservoir"}


def eid(k):
    return f"e{k}"


def ename(k):
    return f"{N[E[k][0]]}–{N[E[k][1]]}"


def frac_txt(q):
    return {Fraction(1, 2): "½"}.get(q, fmt(q))


s = Scene("LP rounding for weighted vertex cover")
for v in range(n):
    s.node(N[v], *POS[N[v]], N[v], r=30)
    x, y, a = INFO[N[v]]
    s.label(f"i{v}", x, y, f"RM {W[v]}k", size=14, weight=700, anchor=a)
for k, (u, v) in enumerate(E):
    s.edge(eid(k), N[u], N[v])
s.label("lg", 1040, 250, "Junctions", size=14, weight=700)
for k, name in enumerate(N):
    s.label(f"lg{k}", 1040, 276 + k * 22, f"{name}  {FULL[name]}", size=13, style="muted")
s.step(f"A water utility must monitor all <b>{m} pipe segments</b>. A station at a junction watches every segment "
       f"meeting there, but station costs differ (RM thousand). Find a <b>cheap set of junctions</b> covering every segment.",
       phase="Problem", title="Monitor every pipe segment at low cost", dur=4.6, still=True)
s.step("Weighted vertex cover is NP-hard. Relax it to a linear program: each junction gets a fraction x(v) in [0, 1] "
       "with x(u) + x(v) ≥ 1 on every segment, minimising Σ cost·x. An LP <b>can</b> be solved exactly and fast.",
       phase="Plan", title="APPROX-MIN-WEIGHT-VC: solve the LP, round at ½", dur=4.4)
s.step("We solve the LP's <i>dual</i> with SIMPLEX: every segment gets a price y(e) ≥ 0, a junction's segments may pay "
       "at most its station cost, and we <b>maximise total price</b>. Its optimum equals the LP optimum (strong duality).",
       phase="Plan", dur=4.4)

piv = [0]


def hook(e, l, y, v):
    piv[0] += 1
    for k in range(m):
        s.set(eid(k), label=frac_txt(y[k]) if y[k] else "", style="blue" if y[k] else None)
    tight = []
    for u in range(n):
        paid = sum(y[k] for k in range(m) if u in E[k])
        s.set(f"i{u}", text=f"paid {frac_txt(paid)}/{W[u]}")
        if paid == W[u]:
            tight.append(u)
        s.set(N[u], style="active" if paid == W[u] else None)
    s.count(pivots=piv[0], total_price=frac_txt(v))
    what = (f"price on <b>{ename(e)}</b> enters the basis" if e < m else f"junction {N[e - m]} gets slack again")
    gone = f"junction <b>{N[l - m]}</b> becomes tight" if l >= m else f"segment {ename(l)} drops to price 0"
    detail = {1: " Orange junctions are <i>tight</i>: their segments pay their full cost.",
              2: " A degenerate pivot: nothing is gained yet, but the basis changes."}.get(piv[0], "")
    s.step(f"Pivot {piv[0]}: {what}, {gone}. Total price = <b>{frac_txt(v)}</b>.{detail}",
           phase="Simplex", title=f"SIMPLEX on the dual: pivot {piv[0]}", dur=2.6 if piv[0] <= 3 else 1.9,
           still=(piv[0] == 4))


C, lp = approx_min_weight_vc(n, E, W, on_pivot=hook)
opt = optimal_weighted_cover(n, E, W)
wc, wo = sum(W[v] for v in C), sum(W[v] for v in opt)
s.step(f"No price can rise any more: the optimum is <b>{float(lp.value):g}</b> after {lp.pivots} pivots. Every cover "
       f"costs at least this, since each segment's price is paid for by a station at one of its ends.",
       phase="LP optimum", title=f"LP optimum z* = {float(lp.value):g}", dur=3.8)

for v in range(n):
    s.set(f"i{v}", text=f"x = {frac_txt(lp.x[v])}")
    s.set(N[v], style="blue" if lp.x[v] == Fraction(1, 2) else ("done" if lp.x[v] == 1 else "muted"))
for k in range(m):
    s.set(eid(k), label="", style=None)
s.count(pivots=lp.pivots, lp_value=f"{float(lp.value):g}")
s.counters.pop("total_price")
s.step(f"Reading the primal from the final slack form gives x̄: PMP = 1, SCH = IND = 0, and the odd cycle "
       f"TPL–HOS–MKT plus RSV sit at <b>½</b>. Cost Σ w·x̄ = {float(lp.value):g}, the same value.",
       phase="Fractional cover", title="The LP's fractional cover x̄", dur=4.2, still=True)

for v in range(n):
    s.set(N[v], style="done" if v in C else "muted")
    s.set(f"i{v}", text=(f"x = {frac_txt(lp.x[v])} → station" if v in C else f"x = {frac_txt(lp.x[v])}"))
for k in range(m):
    s.set(eid(k), style="done")
s.counters.clear()
s.count(rounded=f"RM {wc}k", lp_bound=f"{float(lp.value):g}")
s.step(f"Round: build a station wherever <b>x̄ ≥ ½</b>. Each segment has x(u) + x(v) ≥ 1, so one end is ≥ ½ and "
       f"every segment is watched. Cost <b>RM {wc}k</b> ≤ 2 × {float(lp.value):g}.",
       phase="Round", title=f"Rounded cover: RM {wc}k", dur=4.2)

for v in range(n):
    s.set(N[v], style="blue" if v in opt else "muted")
    s.set(f"i{v}", text=f"RM {W[v]}k")
s.count(rounded=f"RM {wc}k", optimum=f"RM {wo}k", ratio=f"{wc / wo:.2f}")
s.step(f"Brute force over all 2^{n} = {2 ** n} subsets: the cheapest cover is <b>{', '.join(N[v] for v in sorted(opt))}</b> "
       f"for <b>RM {wo}k</b>. The ½ values also pulled in "
       f"{' and '.join(N[v] for v in sorted(C - opt))} (RM {wc - wo}k extra).",
       phase="Exact check", title=f"Brute-force optimum: RM {wo}k", dur=4.2, still=True)

for v in range(n):
    s.set(N[v], style="done" if v in C else "muted")
s.step(f"LP rounding cost <b>RM {wc}k</b> vs the optimum RM {wo}k: ratio <b>{wc / wo:.2f}</b>, inside the guaranteed 2 "
       f"(and the LP proves no cover is below {float(lp.value):g}). Polynomial: one LP solve plus O(V) rounding.",
       phase="Done", title=f"RM {wc}k, {wc / wo:.2f}× the optimum", dur=4.8, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
