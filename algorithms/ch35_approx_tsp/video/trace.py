"""Animation trace for APPROX-TSP-TOUR, driven by the real implementation's hook."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from approx_tsp import approx_tsp_tour, load, mst_cost, optimal_tour, tour_cost  # noqa: E402

st = load(HERE.parent / "data" / "delivery_stops.csv")
C = st.codes
c = st.matrix()
n = len(C)


def px(p):
    return 130 + (p[0] + 4) * 30, 535 - (p[1] + 1) * 25


s = Scene("Approximate TSP tour")
for k, code in enumerate(C):
    s.node(code, *px(st.pts[k]), code, r=30, style="blue" if k == 0 else None)
s.label("lg", 1010, 120, "Stops (km grid)", size=14, weight=700)
for k, code in enumerate(C):
    nm = st.names[k].replace(" (Petaling Jaya hub)", " (PJ hub)")
    s.label(f"lg{k}", 1010, 146 + k * 22, f"{code}  {nm}", size=13, style="muted")
s.step(f"A pharmacy wholesaler's van leaves the <b>depot</b> (blue), must call at all <b>{n - 1} clinics and pharmacies</b> "
       f"once and return. Which round trip is short? Trying every order grows as (n − 1)!.",
       phase="Problem", title="Plan the delivery van's round trip", dur=4.2, still=True)
s.step("Distances are straight-line km, so the <i>triangle inequality</i> holds: a direct hop is never longer "
       "than a detour. APPROX-TSP-TOUR uses this to guarantee a trip at most <b>twice</b> the optimum.",
       phase="Plan", title="APPROX-TSP-TOUR: MST, then a preorder walk", dur=4.0)

def clear_bend(a, b, prefer):
    """A bend for edge a->b whose curve stays clear of every other stop."""
    (x1, y1), (x2, y2) = px(st.pts[a]), px(st.pts[b])
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    for bend in (prefer, 3 * prefer, -prefer, -3 * prefer, 5 * prefer, -5 * prefer):
        cx, cy = (x1 + x2) / 2 - dy / d * bend, (y1 + y2) / 2 + dx / d * bend
        pts = [((1 - u) ** 2 * x1 + 2 * u * (1 - u) * cx + u * u * x2, (1 - u) ** 2 * y1 + 2 * u * (1 - u) * cy + u * u * y2)
               for u in (k / 40 for k in range(41))]
        if all(math.hypot(qx - X, qy - Y) > 42 for v in range(n) if v not in (a, b)
               for X, Y in [px(st.pts[v])] for qx, qy in pts):
            return bend
    return prefer


mst_km = [0.0]
added = [0]


def eid(a, b):
    return "t_" + "_".join(sorted((C[a], C[b])))


def hook(event, u, p):
    if event == "mst":
        if p is None:
            s.set(C[u], style="done")
            s.step(f"Step 1: MST-PRIM grows a minimum spanning tree from the depot <b>{C[u]}</b>, always adding the "
                   f"shortest link from the tree to a stop not yet in it.", phase="Build MST",
                   title="Step 1: minimum spanning tree from the depot", dur=3.0)
            return
        added[0] += 1
        mst_km[0] += c[u][p]
        s.edge(eid(u, p), C[p], C[u], label=f"{c[u][p]:.1f}", style="active")
        s.set(C[u], style="active")
        s.count(tree_km=f"{mst_km[0]:.1f}")
        s.step(f"Closest stop to the tree: <b>{C[u]}</b>, {c[u][p]:.1f} km from {C[p]}. Add link {C[p]}–{C[u]}.",
               dur=1.9 if added[0] < 3 else 1.5)
        s.set(eid(u, p), style="done")
        s.set(C[u], style="done")


H, pi = approx_tsp_tour(c, 0, on_step=lambda e, a, b: hook(e, a, b) if e == "mst" else None)
T = mst_cost(c, pi)
opt, oc = optimal_tour(c, 0)
h = tour_cost(c, H)
s.step(f"The tree joins all {n} stops with <b>{T:.1f} km</b> of links. Remove one leg of the best round trip and "
       f"you get a spanning tree, so the optimum is <b>at least {T:.1f} km</b>.",
       phase="Lower bound", title=f"MST = {T:.1f} km ≤ optimal tour", dur=3.8, still=True)

for v in range(n):
    if pi[v] is not None:
        s.set(eid(v, pi[v]), style="muted", label="")
s.set(C[0], sub="#1", style="blue")
s.count(tree_km=f"{T:.1f}", route_km="0.0")
s.step(f"Step 2: walk the tree in <b>preorder</b> from the depot (children in list order) and drive to each stop "
       f"the first time the walk meets it. A full walk would cross every link twice: 2 × {T:.1f} = {2 * T:.1f} km.",
       phase="Preorder walk", title="Step 2: visit stops in preorder", dur=3.8)

route = 0.0
for k in range(1, n + 1):
    a, b = H[k - 1], H[k % n]
    route += c[a][b]
    s.edge(f"h{k}", C[a], C[b], directed=True, style="chosen", bend=clear_bend(a, b, 14))
    s.count(tree_km=f"{T:.1f}", route_km=f"{route:.1f}")
    tree_link = pi[b] == a or pi[a] == b
    if k == n:
        s.step(f"All stops visited: drive straight back to the depot ({c[a][b]:.1f} km). Tour H = <b>{h:.1f} km</b>, "
               f"within the {2 * T:.1f} km of the full walk.", phase="Close the tour", dur=3.2, still=True)
        break
    s.set(C[b], style="active", sub=f"#{k + 1}")
    if tree_link:
        cap = f"Next in preorder: <b>{C[b]}</b>, along tree link {C[a]}–{C[b]} ({c[a][b]:.1f} km)."
        d = 1.6
    else:
        cap = (f"The walk would now back up through the tree to reach <b>{C[b]}</b>; skip the visited stops and drive "
               f"{C[a]} → {C[b]} directly ({c[a][b]:.1f} km). The triangle inequality says this shortcut is never longer.")
        d = 3.0 if k == 4 else 2.0
    s.step(cap, dur=d)
    s.set(C[b], style="done")

for k in range(1, n + 1):
    s.hide(f"h{k}")
for v in range(n):
    if pi[v] is not None:
        s.hide(eid(v, pi[v]))
for k in range(n):
    s.edge(f"o{k}", C[opt[k]], C[opt[(k + 1) % n]], directed=True, style="blue", bend=clear_bend(opt[k], opt[(k + 1) % n], -14))
for v in range(n):
    s.set(C[v], sub=None if v else "#1")
s.count(approx_km=f"{h:.1f}", optimum_km=f"{oc:.1f}")
s.counters.pop("tree_km"); s.counters.pop("route_km")
s.step(f"For checking only: brute force over all {n - 1}! = {math.factorial(n - 1)} orders finds the best trip, <b>{oc:.1f} km</b> (blue): "
       f"{' → '.join(C[v] for v in opt + [opt[0]])}.", phase="Exact check",
       title=f"Brute-force optimum: {oc:.1f} km", dur=4.0, still=True)

for k in range(n):
    s.hide(f"o{k}")
for k in range(1, n + 1):
    s.show(f"h{k}")
    s.set(f"h{k}", style="done")
s.count(approx_km=f"{h:.1f}", optimum_km=f"{oc:.1f}", ratio=f"{h / oc:.2f}")
s.step(f"The MST tour is <b>{h:.1f} km</b> against the optimum {oc:.1f} km: ratio <b>{h / oc:.2f}</b>, inside the "
       f"guaranteed 2 (bound: 2 × MST = {2 * T:.1f} km). It costs one MST, <b>Θ(V²)</b> on a complete graph.",
       phase="Done", title=f"Van route {h:.1f} km, {h / oc:.2f}× the optimum", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
