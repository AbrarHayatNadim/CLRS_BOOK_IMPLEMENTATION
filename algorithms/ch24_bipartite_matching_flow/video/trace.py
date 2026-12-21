"""Animation trace for maximum bipartite matching via flow, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from bipartite_matching_flow import build_flow_network, load, maximum_matching  # noqa: E402

inst = load(HERE.parent / "data" / "qualified.csv")
D, O = inst.drivers, inst.orders
nl, nr = len(D), len(O)
VEH = {"Aiman": "chiller van", "Bala": "chiller van", "Chen": "panel van", "Devi": "lorry", "Eric": "chiller van"}
JOB = {"O1": "frozen food", "O2": "medicines", "O3": "furniture", "O4": "documents", "O5": "gas cylinders"}
ROWS = [140, 235, 330, 425, 520]
LX, RX, BW, BH = 300, 790, 150, 56
net, S_, T_ = build_flow_network(nl, nr, inst.pairs)


def vid(x):
    """Scene id of flow-network vertex x."""
    if x == S_:
        return "s"
    if x == T_:
        return "t"
    return "L" + D[x - 1] if x <= nl else "R" + O[x - 1 - nl]


def kind(i):
    u, v, _ = net.edges[i]
    return "s" if u == S_ else "t" if v == T_ else "m"


s = Scene("Bipartite matching via maximum flow")
for k, d in enumerate(D):
    s.box("L" + d, LX, ROWS[k] - BH / 2, d, sub=VEH[d], w=BW, h=BH)
for k, o in enumerate(O):
    s.box("R" + o, RX, ROWS[k] - BH / 2, o, sub=JOB[o], w=BW, h=BH)
s.label("hl", LX + BW / 2, 96, "Drivers (L)", size=15, weight=700, anchor="middle")
s.label("hr", RX + BW / 2, 96, "Orders (R)", size=15, weight=700, anchor="middle")
for i, (u, v, _) in enumerate(net.edges):
    if kind(i) == "m":
        s.edge(f"e{i}", vid(u), vid(v))
s.count(served=0, paths=0)
s.step("A courier has <b>5 drivers</b> and <b>5 urgent orders</b>. A line means the driver's vehicle and permits "
       "qualify for that order. Each driver takes one order. How many orders can be served <b>at once</b>?",
       phase="Problem", title="Assign drivers to orders they qualify for", dur=4.2, still=True)

s.node("s", 110, 330, "s", r=30)
s.node("t", 1170, 330, "t", r=30)
for i, (u, v, _) in enumerate(net.edges):
    if kind(i) == "m":
        s.set(f"e{i}", directed=True)
    else:
        s.edge(f"e{i}", vid(u), vid(v), label="0/1", directed=True)
s.label("lg1", 470, 566, "every capacity is 1; middle edges: grey = flow 0, green = flow 1", size=13, style="muted",
        anchor="middle")
s.step("CLRS 24.3: add a source s with an edge to every driver and a sink t fed by every order, and make "
       "<b>every capacity 1</b>. An integral flow now picks each driver and each order at most once.",
       phase="Construct", title="Build the flow network G′", dur=4.0, still=True)

st = {"k": 0}


def hook(event, p, f):
    path = [S_]
    for i, d in p:
        u, v, _ = net.edges[i]
        path.append(v if d > 0 else u)
    if event == "path":
        st["k"] += 1
        k = st["k"]
        for x in path:
            s.set(vid(x), style="active")
        rev = []
        for i, d in p:
            u, v, _ = net.edges[i]
            if d > 0:
                s.set(f"e{i}", style="active")
            else:
                rev.append((u, v))
                s.edge(f"r{i}", vid(v), vid(u), directed=True, style="red", label="undo", bend=-26)
                s.set(f"e{i}", style="muted")
        d0 = D[path[1] - 1]
        if rev:
            u, v = rev[0]
            old, o_old = D[u - 1], O[v - 1 - nl]
            o_new = O[path[-2] - 1 - nl]
            msg = (f"DFS: <b>{d0}</b> needs {o_old}, which {old} holds. The red reverse arc lets {old} give it up and "
                   f"take <b>{o_new}</b> instead: one more order served, nobody loses out.")
        else:
            o = O[path[2] - 1 - nl]
            msg = f"DFS finds s → <b>{d0}</b> → <b>{o}</b> → t: {o} is still free. Push 1 unit of flow."
        s.count(served=k - 1, paths=k - 1)
        s.step(msg, phase=f"Path {k}", title="Augmenting path in the residual network", dur=3.8 if rev else 3.1,
               still=(k == 2))
    else:
        k = st["k"]
        for i in range(len(net.edges)):
            s.remove(f"r{i}")
            if kind(i) == "m":
                s.set(f"e{i}", style="done" if f[i] else "default")
            else:
                s.set(f"e{i}", style="done" if f[i] else "default", label=f"{f[i]}/1")
        for x in range(net.n):
            s.set(vid(x), style="default")
        matched = sorted((D[u - 1], O[v - 1 - nl]) for i, (u, v, _) in enumerate(net.edges)
                         if kind(i) == "m" and f[i])
        s.count(served=k, paths=k)
        s.step(f"Augment by 1: flow = <b>{k}</b>. Current plan: {', '.join(f'{a}→{b}' for a, b in matched)}.",
               phase=f"Path {k}", dur=2.5)


M, k, _, f = maximum_matching(nl, nr, inst.pairs, on_step=hook)
for name in ("LBala", "LEric", "RO1"):
    s.set(name, style="red")
s.step("DFS now fails: <i>Eric</i> qualifies only for O1, and O1's holder <i>Bala</i> has no other option. "
       "Bala and Eric compete for a single order, so at most 4 orders can ever be served.",
       phase="Stop", title="No augmenting path is left", dur=3.8)
for x in range(net.n):
    s.set(vid(x), style="default")
for i in range(len(net.edges)):
    if kind(i) != "m" or not f[i]:
        s.hide(f"e{i}")
s.hide("s", "t", "lg1")
for l, r in M:
    s.set("L" + D[l], style="done")
    s.set("R" + O[r], style="done")
served = {r for _, r in M}
for r in range(nr):
    if r not in served:
        s.set("R" + O[r], style="muted")
for l in range(nl):
    if l not in {a for a, _ in M}:
        s.set("L" + D[l], style="muted")
s.step(f"The edges carrying flow are the matching: <b>{', '.join(f'{D[l]}→{O[r]}' for l, r in M)}</b>. "
       f"<b>{len(M)} of {nr}</b> orders served (|M| = |f|); O5 waits for the next shift and Eric is on standby.",
       phase="Done", title="Maximum matching = maximum flow = 4", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
