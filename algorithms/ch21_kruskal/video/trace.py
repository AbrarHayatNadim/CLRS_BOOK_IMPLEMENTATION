"""Animation trace for Kruskal's algorithm, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from kruskal import load, mst_kruskal  # noqa: E402

net = load(HERE.parent / "data" / "fibre_routes.csv")
N = net.names
POS = {"TGL": (190, 140), "GZP": (480, 150), "KSG": (860, 140), "MNK": (130, 350), "DHK": (430, 340),
       "NSD": (760, 300), "NGJ": (640, 470), "MSG": (360, 500)}
FULL = {"TGL": "Tangail", "GZP": "Gazipur", "KSG": "Kishoreganj", "MNK": "Manikganj", "DHK": "Dhaka",
        "NSD": "Narsingdi", "NGJ": "Narayanganj", "MSG": "Munshiganj"}
LX, LY0, LH, LW = 1040, 118, 33, 200


def eid(e):
    return f"e_{N[e[0]]}_{N[e[1]]}"


def root(ds, x):                                   # read-only FIND-SET (no path compression in the trace)
    while ds.p[x] != x:
        x = ds.p[x]
    return x


s = Scene("Kruskal's algorithm")
for name in N:
    s.node(name, *POS[name], name, r=30)
for e in net.edges:
    s.edge(eid(e), N[e[0]], N[e[1]], label=str(e[2]))
s.label("legend", 60, 562, "  ·  ".join(f"{k} = {v}" for k, v in FULL.items()), size=13, weight=500)
s.step("A telecom operator must link 8 district towns around Dhaka with fibre. Each line is a possible trench (km). "
       "Connect <b>every town</b> with the <b>least total trench</b>.",
       phase="Problem", title="Lay fibre between towns at least cost", dur=3.6, still=True)
st = {"km": 0, "links": 0, "seen": 0, "rejects": 0}
rows = {}


def hook(event, x, ds):
    if event == "sorted":
        s.label("lt", LX, LY0 - 10, "Trenches, shortest first", size=14, weight=700)
        for k, e in enumerate(x):
            rows[e] = f"r{k}"
            s.box(f"r{k}", LX, LY0 + k * LH, f"{N[e[0]]}–{N[e[1]]}  {e[2]} km", w=LW, h=LH - 3)
        s.step("Sort all 13 trenches by length. Every town starts as its own one-town set (MAKE-SET). "
               "Kruskal greedily takes the shortest trench that joins two <b>different</b> sets.",
               phase="Sort", title="Shortest safe trench first", dur=3.2)
        return
    e = x
    u, v, w = e
    st["seen"] += 1
    ru, rv = N[root(ds, u)], N[root(ds, v)]
    s.set(rows[e], style="active")
    if event == "accept":
        st["km"] += w
        st["links"] += 1
        s.set(eid(e), style="done")
        s.set(N[u], style="done")
        s.set(N[v], style="done")
        s.count(km=st["km"], links=st["links"])
        s.step(f"<b>{N[u]}–{N[v]} ({w} km)</b>: FIND-SET gives {ru} and {rv}, different sets, so the trench is safe. "
               f"Lay it and UNION the two sets.", phase="Accept", dur=2.4, still=(st["links"] == 2))
        s.set(rows[e], style="done")
    else:
        st["rejects"] += 1
        s.set(eid(e), style="red")
        s.count(km=st["km"], links=st["links"])
        s.step(f"<b>{N[u]}–{N[v]} ({w} km)</b>: both towns are already in the set of {ru}. "
               f"This trench would only close a loop, so skip it.", phase="Reject", dur=2.3 if st["rejects"] > 1 else 2.8,
               still=(st["rejects"] == 1))
        s.set(eid(e), style="muted", label="")
        s.set(rows[e], style="muted")


A = mst_kruskal(len(N), net.edges, on_step=hook)
total, allkm = sum(e[2] for e in A), sum(e[2] for e in net.edges)
s.step(f"All 8 towns connected with <b>{len(A)} trenches, {total} km</b> instead of {allkm} km for every route. "
       f"With sorting, Kruskal runs in <b>O(E lg V)</b>.", phase="Done",
       title="Minimum spanning tree: 315 km of fibre", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
