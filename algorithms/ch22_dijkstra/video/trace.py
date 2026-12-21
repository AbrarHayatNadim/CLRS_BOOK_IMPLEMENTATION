"""Animation trace for Dijkstra's algorithm, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from dijkstra import INF, dijkstra, load, path_to  # noqa: E402

g = load(HERE.parent / "data" / "roads.csv")
N = g.names
n = len(N)
POS = {"SA": (150, 290), "SJ": (330, 180), "PC": (400, 390), "PJ": (570, 240), "BS": (760, 150),
       "KLC": (930, 250), "CH": (960, 400)}
FULL = {"SA": "Shah Alam (hub)", "SJ": "Subang Jaya", "PC": "Puchong", "PJ": "Petaling Jaya", "BS": "Bangsar",
        "KLC": "KL city centre", "CH": "Cheras"}
# (dx, dy, anchor) of each place's d label, chosen to stay clear of its roads
D_AT = {"SA": (0, 52, "middle"), "SJ": (0, -40, "middle"), "PC": (0, 52, "middle"), "PJ": (0, 52, "middle"),
        "BS": (0, -40, "middle"), "KLC": (40, 5, "start"), "CH": (0, 52, "middle")}
QW, QY = 120, 500


def eid(u, v):
    return "e_" + "_".join(sorted((N[u], N[v])))


def dtxt(x):
    return "d ∞" if x == INF else f"d {x} min"


s = Scene("Dijkstra's algorithm")
for name in N:
    s.node(name, *POS[name], name, r=30)
    dx, dy, anc = D_AT[name]
    s.label("d" + name, POS[name][0] + dx, POS[name][1] + dy, "", size=14, weight=700, anchor=anc)
for u in range(n):
    for v, w in g.adj[u]:
        if u < v:
            s.edge(eid(u, v), N[u], N[v], label=str(w))
s.label("lg", 1060, 112, "Places", size=14, weight=700)
for k, name in enumerate(N):
    s.label(f"lg{k}", 1060, 138 + k * 22, f"{name}  {FULL[name]}", size=13, style="muted")
s.label("lgn", 1060, 300, "minutes per road (illustrative)", size=13, style="muted")
s.step("A courier firm's hub in <b>Shah Alam</b> dispatches vans across the Klang Valley. Each road shows typical "
       "driving minutes. What is the <b>fastest route</b> from the hub to every drop-off area?",
       phase="Problem", title="Fastest delivery routes from the hub", dur=3.6, still=True)

settled = set()
st = {"first": True, "relaxed": 0}
last_d = {}                                            # d value of each place as last shown


def show(d, pi, Q):
    for v in range(n):
        s.set("d" + N[v], text=dtxt(d[v]))
    for k, v in enumerate(sorted(Q.a, key=lambda x: (d[x], x))):
        s.set("q" + N[v], x=row_x(n, k, QW, 10), sub=dtxt(d[v]))
    tree = {(pi[v], v) for v in range(n) if pi[v] is not None}
    for u in range(n):
        for v, _ in g.adj[u]:
            if u < v:
                on = (u, v) in tree or (v, u) in tree
                s.set(eid(u, v), style=("done" if (pi[v] == u and v in settled) or (pi[u] == v and u in settled)
                                        else "blue" if on else "default"))


def hook(event, info, d, pi, Q):
    if event == "extract":
        u = info
        if st["first"]:
            st["first"] = False
            s.label("qlab", row_x(n, 0, QW, 10), QY - 12, "Min-priority queue Q (smallest d on the left)",
                    size=14, weight=700)
            order0 = [u] + sorted(Q.a, key=lambda x: (d[x], x))
            for k, x in enumerate(order0):
                s.box("q" + N[x], row_x(n, k, QW, 10), QY + 6, N[x], sub=dtxt(d[x]), w=QW, h=54)
            for v in range(n):
                s.set("d" + N[v], text=dtxt(d[v]))
            s.count(settled=0, relaxed=0)
            s.step("INITIALIZE-SINGLE-SOURCE: the hub gets d = 0, every other place d = ∞. All 7 go into a "
                   "min-priority queue keyed by d.", phase="Initialise", title="Settle the closest place first", dur=3.0)
        settled.add(u)
        s.remove("q" + N[u])
        show(d, pi, Q)
        for v in range(n):
            s.set(N[v], style="done" if v in settled and v != u else "default")
        s.set(N[u], style="active")
        s.count(settled=len(settled), relaxed=st["relaxed"])
        if pi[u] is None:
            msg = "EXTRACT-MIN gives the hub <b>SA</b> (d = 0). Now relax the roads leaving it."
        else:
            msg = (f"EXTRACT-MIN gives <b>{N[u]}</b> at <b>{d[u]} min</b>, via {N[pi[u]]}. No unsettled place is "
                   f"closer, and roads are never negative, so no later detour can beat it: {N[u]} is settled.")
        s.step(msg, phase="Extract-min", dur=2.4 if pi[u] is not None else 2.0, still=(N[u] == "PJ"))
        s.set(N[u], style="done")
    elif event == "relax":
        u, v, w, improved = info
        if v in settled:
            return                                     # never improves (w >= 0); not worth a step
        if improved:
            st["relaxed"] += 1
        old = last_d.get(v, INF)
        last_d[v] = d[v]
        show(d, pi, Q)
        s.set(eid(u, v), style="active")
        s.set(N[v], style="blue" if improved else "default")
        if improved:
            s.set("q" + N[v], style="blue")
        s.count(settled=len(settled), relaxed=st["relaxed"])
        if improved and old == INF:
            msg = f"RELAX {N[u]}→{N[v]}: {d[u]} + {w} = <b>{d[v]} min</b> beats ∞. DECREASE-KEY moves {N[v]} up the queue."
        elif improved:
            msg = (f"RELAX {N[u]}→{N[v]}: {d[u]} + {w} = <b>{d[v]} min</b> beats the {old} min found earlier: "
                   f"a faster way in. Set {N[v]}.π = {N[u]} and DECREASE-KEY.")
        else:
            msg = f"RELAX {N[u]}→{N[v]}: {d[u]} + {w} = {d[u] + w} min, no better than {d[v]} min. Keep the old route."
        s.step(msg, phase="Relax", dur=2.2 if improved else 1.8, still=(N[u], N[v]) == ("KLC", "CH"))
        s.set("q" + N[v], style="default")
        s.set(N[v], style="default")


order, d, pi = dijkstra(g.adj, N.index("SA"), on_step=hook)
route = path_to(pi, N.index("CH"))
on = {frozenset(e) for e in zip(route, route[1:])}
for u in range(n):
    s.set(N[u], style="red" if u in route else "done")
    for v, _ in g.adj[u]:
        if u < v:
            tree = pi[v] == u or pi[u] == v
            s.set(eid(u, v), style="red" if frozenset((u, v)) in on else "done" if tree else "muted")
s.remove("qlab")
s.step(f"Queue empty: the coloured roads form the <b>shortest-path tree</b>. In red, the Cheras van's route "
       f"<b>{' → '.join(N[v] for v in route)}</b>: <b>{d[route[-1]]} min</b>, beating the Puchong route (53 min).",
       phase="Done", title="Shortest-path tree from the hub", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
