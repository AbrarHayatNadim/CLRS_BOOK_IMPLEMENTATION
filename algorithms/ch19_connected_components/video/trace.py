"""Animation trace for CONNECTED-COMPONENTS, driven by the real implementation's hook.
Left: the account graph (edge label = shared device). Right: the collection of disjoint sets,
one row per set, as in CLRS Figure 19.1; chips glide between rows when two sets are united."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from connected_components import RING_MIN, connected_components, load  # noqa: E402

accounts, edges = load(HERE.parent / "data" / "device_logins.csv")
POS = {"A1": (120, 190), "A2": (330, 160), "A3": (230, 330), "A4": (470, 190), "A5": (630, 260),
       "A8": (480, 380), "A6": (120, 470), "A7": (330, 490), "A9": (600, 490)}
PX, PY0, PDY, CW = 760, 112, 49, 58          # sets panel
s = Scene("Connected components")
idx = {a: k for k, a in enumerate(accounts)}

for a in accounts:
    s.node(f"v{a}", *POS[a], a, r=28)
for j, (u, v, d) in enumerate(edges):
    s.edge(f"e{j}", f"v{u}", f"v{v}", label=d, bend={"D3": -30, "D6": 30}[d] if (u, v) == ("A4", "A5") else 0)
s.label("gt", 380, 112, "accounts linked by a shared device", size=15, anchor="middle", weight=700, style="muted")
s.count(edges_done=0, unions=0, sets=0)
s.step(f"A bank sees <b>{len(accounts)} accounts</b> log in from 7 devices. Accounts that share a device, directly "
       f"or through a chain, may be run by one fraud ring. Which accounts belong together?", phase="Problem",
       title="Find fraud rings from shared devices", dur=4.6, still=True)


plan = ["CONNECTED-COMPONENTS(G)", "  for each vertex v:  MAKE-SET(v)", "  for each edge (u, v):",
        "    if FIND-SET(u) ≠ FIND-SET(v):", "      UNION(u, v)", "", "SAME-COMPONENT(u, v)",
        "  return FIND-SET(u) == FIND-SET(v)"]
for k, line in enumerate(plan):
    s.label(f"pl{k}", 780, 170 + k * 36, line.replace("  ", "\u2003"), size=18, weight=700 if not line.startswith(" ") else 500,
            style="blue" if not line.startswith(" ") else None)
s.step("One set per account; every shared device either <b>merges two sets</b> or is skipped. When all edges are "
       "processed, each set is one connected component.", phase="Plan", title="Components by repeated UNION", dur=4.0)
s.remove(*[f"pl{k}" for k in range(len(plan))])


def root(ds, x):                       # walk to the root without compressing (the picture must not change the run)
    while ds.p[x] != x:
        x = ds.p[x]
    return x


def sets_of(ds):
    g = {}
    for a in accounts:
        g.setdefault(root(ds, a), []).append(a)
    return sorted(g.values(), key=lambda c: idx[c[0]])


def panel(ds, hi=()):
    rows = sets_of(ds)
    for k in range(len(accounts)):
        if k < len(rows):
            s.rect(f"row{k}", PX - 10, PY0 + k * PDY - 4, 480, 44, style="blue" if set(rows[k]) & set(hi) else "muted")
            s.show(f"row{k}")
        elif f"row{k}" in s.el:
            s.hide(f"row{k}")
    for k, c in enumerate(rows):
        for j, a in enumerate(c):
            s.box(f"c{a}", PX + j * (CW + 6), PY0 + k * PDY, a, w=CW, h=36,
                  style="chosen" if a in hi else "default")
    s.count(sets=len(rows))
    return rows


s.label("pt", PX + 230, 92, "disjoint sets (one row per set)", size=15, anchor="middle", weight=700, style="muted")
s.hide("pt")
ctx = {"j": 0, "unions": 0}


def hook(event, info):
    ds = info["ds"]
    if event == "make_sets":
        s.show("pt")
        panel(ds)
        s.count(edges_done=0, unions=0)
        s.step("CONNECTED-COMPONENTS starts with MAKE-SET for every vertex: <b>9 sets of one account</b>.",
               phase="MAKE-SET", title="CONNECTED-COMPONENTS(G)", dur=3.2)
        return
    j = ctx["j"]
    ctx["j"] += 1
    u, v, d, merged = info["u"], info["v"], info["label"], info["merged"]
    for a in accounts:
        s.set(f"v{a}", style="default")
    s.set(f"v{u}", style="active")
    s.set(f"v{v}", style="active")
    s.set(f"e{j}", style="active" if merged else "red")
    if merged:
        ctx["unions"] += 1
    rows = panel(ds, hi=(u, v))
    s.count(edges_done=j + 1, unions=ctx["unions"])
    if merged:
        size = len([c for c in rows if u in c][0])
        cap = (f"Device {d} links {u} and {v}. FIND-SET gives different representatives, so <b>UNION({u}, {v})</b>: "
               f"their sets merge into one of {size} accounts.")
    else:
        cap = (f"Device {d} links {u} and {v}, but FIND-SET({u}) = FIND-SET({v}): they are <b>already in the same "
               f"set</b>. No union; this edge only closes a cycle.")
    s.step(cap, phase=f"Edge {j + 1} of {len(edges)}", title=f"Edge ({u}, {v}) via {d}", dur=3.0 if j < 4 else 2.5,
           still=(j == 1 or (not merged and j == 3)))
    s.set(f"e{j}", style="done" if merged else "muted")


cc = connected_components(accounts, edges, on_step=hook)
groups = cc.groups()
rows = panel(cc.ds)
styles = ["red", "blue", "done", "muted"]
gst = {}
for k, g in enumerate(groups):
    for a in g:
        gst[a] = styles[k] if len(g) >= RING_MIN else ("done" if len(g) > 1 else "muted")
for a in accounts:
    s.set(f"v{a}", style="default")
for a in ("A2", "A8"):
    s.set(f"v{a}", style="active")
s.step(f"SAME-COMPONENT(A2, A8): FIND-SET(A2) ≠ FIND-SET(A8), so <b>false</b>: no chain of shared devices connects "
       f"them. SAME-COMPONENT(A1, A3) is <b>{str(cc.same_component('A1', 'A3')).lower()}</b>.",
       phase="Query", title="SAME-COMPONENT(u, v)", dur=3.2)
for a in accounts:
    s.set(f"v{a}", style=gst[a])
    s.set(f"c{a}", style=gst[a])
rings = [g for g in groups if len(g) >= RING_MIN]
for k, c in enumerate(rows):
    big = len(c) >= RING_MIN
    s.set(f"row{k}", style="red" if big else "muted", label=None)
s.step(f"<b>{len(groups)} components</b> after {cc.unions} unions. {len(rings)} groups of {RING_MIN}+ accounts share "
       f"devices: " + " and ".join("{" + ", ".join(g) + "}" for g in rings) + ", flagged for review as possible "
       f"fraud rings.", phase="Done", title="Suspected fraud rings", dur=5.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
