"""Animation trace for Prim's algorithm, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from prim import INF, load, mst_prim  # noqa: E402

g = load(HERE.parent / "data" / "power_lines.csv")
N = g.names
n = len(N)
POS = {"NLI": (200, 140), "KKL": (620, 120), "SBN": (380, 260), "KPH": (720, 290), "BHU": (920, 220),
       "PD": (160, 400), "RBU": (500, 420), "TPN": (840, 430)}
FULL = {"SBN": "Seremban (substation)", "NLI": "Nilai", "PD": "Port Dickson", "RBU": "Rembau", "KPH": "Kuala Pilah",
        "KKL": "Kuala Klawang", "TPN": "Tampin", "BHU": "Bahau"}
QW, QY = 120, 498


def eid(u, v):
    return "e_" + "_".join(sorted((N[u], N[v])))


def ktxt(k):
    return "key ∞" if k == INF else f"key {k}"


s = Scene("Prim's algorithm")
for name in N:
    s.node(name, *POS[name], name, r=30)
for u in range(n):
    for v, w in g.adj[u]:
        if u < v:
            s.edge(eid(u, v), N[u], N[v], label=str(w))
s.label("lg", 1010, 112, "Towns", size=14, weight=700)
for k, name in enumerate(N):
    s.label(f"lg{k}", 1010, 138 + k * 22, f"{name}  {FULL[name]}", size=13, style="muted")
s.step("A utility planner must run power lines from the <b>Seremban substation</b> so all 8 towns are on the grid, "
       "using the <b>least total line length</b> (km per possible route).",
       phase="Problem", title="Plan power lines from a substation", dur=3.6, still=True)

s.label("qlab", row_x(n, 0, QW, 10), QY - 12, "Min-priority queue Q (smallest key on the left)", size=14, weight=700)
in_q = set(range(n))
first = {"done": False}
st = {"km": 0}


def layout_q(key):
    for k, v in enumerate(sorted(in_q, key=lambda x: (key[x], x))):
        s.set("q" + N[v], x=row_x(n, k, QW, 10), sub=ktxt(key[v]))


def hook(event, u, v, key, pi, Q):
    U = N[u]
    if event == "extract":
        if not first["done"]:                       # show the initial queue just before the first extraction
            first["done"] = True
            for k, x in enumerate(sorted(range(n), key=lambda x: (0 if x == u else INF, x))):
                s.box("q" + N[x], row_x(n, k, QW, 10), QY + 6, N[x], sub=ktxt(0 if x == u else INF), w=QW, h=54)
            for x in range(n):
                s.set(N[x], sub=ktxt(0 if x == u else INF))
            s.step("MST-PRIM starts every town at key ∞ (no line yet) except the root SBN at 0, "
                   "and puts all of them in a min-priority queue.", phase="Initialise",
                   title="Grow one tree from the substation", dur=3.0)
        in_q.discard(u)
        s.remove("q" + U)
        layout_q(key)
        s.set(U, style="active")
        if pi[u] is not None:
            s.set(eid(pi[u], u), style="done")
            st["km"] += key[u]
        s.count(km=st["km"], connected=n - len(in_q))
        msg = (f"EXTRACT-MIN gives <b>{U}</b>: the cheapest town to connect, via {N[pi[u]]} for <b>{key[u]} km</b>. "
               f"That line is now part of the grid." if pi[u] is not None else
               f"EXTRACT-MIN gives the root <b>{U}</b> (key 0). Now look at its neighbours.")
        s.step(msg, phase="Extract-min", dur=2.0, still=(U == "PD"))
        s.set(U, style="done")
    elif event == "decrease":
        V = N[v]
        old = s.el["q" + V]["sub"]
        for x, _ in g.adj[v]:                       # the previous candidate line into V is no longer the best
            if s.el[eid(x, v)].get("style") == "blue":
                s.set(eid(x, v), style="muted")
        s.set(eid(u, v), style="blue")
        s.set(V, sub=ktxt(key[v]), style="blue")
        layout_q(key)
        s.set("q" + V, style="blue")
        s.step(f"Line {U}–<b>{V}</b> is {key[v]} km, cheaper than {V}'s {old}: set {V}.pi = {U} and "
               f"<b>DECREASE-KEY</b> to {key[v]}.", phase="Decrease-key", dur=1.7, still=(V == "KPH" and U == "TPN"))
        s.set("q" + V, style="default")
        s.set(V, style="default")


order, key, pi = mst_prim(g.adj, N.index("SBN"), on_step=hook)
for x in range(n):
    for y, _ in g.adj[x]:
        if x < y and s.el[eid(x, y)].get("style") != "done":
            s.set(eid(x, y), style="muted")
s.remove("qlab")
total = sum(key[v] for v in order if pi[v] is not None)
s.step(f"Queue empty: all 8 towns are on the grid with <b>7 lines, {total} km</b>. "
       f"With a binary heap Prim runs in <b>O(E lg V)</b>.", phase="Done",
       title=f"Minimum spanning tree: {total} km of line", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
