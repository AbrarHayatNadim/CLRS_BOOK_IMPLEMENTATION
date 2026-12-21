"""Animation trace for strongly connected components, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from scc import internal_flow, load, strongly_connected_components  # noqa: E402

g = load(HERE.parent / "data" / "payments.csv")
N = g.names
n = len(N)
POS = {"A": (130, 220), "B": (300, 140), "C": (270, 340), "D": (470, 270), "E": (640, 160), "F": (650, 360),
       "G": (850, 200), "H": (1050, 260), "I": (1000, 420)}
BEND = {("G", "H"): 22, ("H", "G"): 22}
LW, LY = 104, 494
RECTS = [(85, 98, 262, 296), (420, 112, 280, 300), (800, 128, 300, 182), (945, 350, 110, 112)]


def eid(u, v):
    return f"e_{N[u]}_{N[v]}"


s = Scene("Strongly connected components")
for name in N:
    s.node(name, *POS[name], name, r=30)
for u in range(n):
    for v in g.adj[u]:
        s.edge(eid(u, v), N[u], N[v], directed=True, label=f"{g.amount[(u, v)] // 1000}k",
               bend=BEND.get((N[u], N[v]), 0))
s.step("Nine anonymised bank accounts; an arrow is a payment (RM thousands). Money that flows round and comes back "
       "is a laundering signal. Which accounts can all reach each other through payments?",
       phase="Problem", title="Spot circular payments between accounts", dur=3.8, still=True)
s.step("A group in which every account can reach every other is a <b>strongly connected component</b>. "
       "Plan: DFS for finish times, reverse every payment, then DFS again in decreasing finish time.",
       phase="Plan", title="Two depth-first searches and a transpose", dur=3.2)
s.label("llab", row_x(n, 0, LW, 10), LY - 12, "Pass 1 finish order (latest finish on the left)", size=14, weight=700)
stack, order_ids = [], []
st = {"comp": 0, "pass": 1}
COMPSTYLE = []


def place_list():
    for k, lid in enumerate(order_ids):
        s.set(lid, x=row_x(n, k, LW, 10))


def hook(event, u, info):
    U = N[u] if u is not None else None
    if event == "discover1":
        if stack:
            s.set(eid(stack[-1], u), style="chosen")
        stack.append(u)
        s.set(U, style="active")
        s.count(time=info)
        first = len(stack) == 1
        s.step((f"Pass 1 starts a DFS tree at <b>{U}</b>." if first else f"Follow the payment to <b>{U}</b>.")
               + f" Discovered at time {info}.", phase="Pass 1: DFS(G)", title="Pass 1: finish times on G", dur=1.1)
        s.set(U, style="blue")
    elif event == "finish1":
        stack.pop()
        s.set(U, style="done")
        order_ids.insert(0, "L" + U)
        s.box("L" + U, row_x(n, 0, LW, 10), LY + 6, U, sub=f"f = {info}", w=LW, h=52, style="chosen")
        place_list()
        s.count(time=info)
        s.step(f"<b>{U}</b> has no unexplored payments left: it finishes at time <b>{info}</b>.",
               phase="Pass 1: DFS(G)", dur=1.2, still=(U == "A"))
        s.set("L" + U, style="default")
    elif event == "transpose":
        for x in range(n):
            for y in g.adj[x]:
                s.set(eid(x, y), a=N[y], b=N[x], style="default", bend=-BEND.get((N[x], N[y]), 0))
            s.set(N[x], style="default")
        s.set("llab", text="Pass 2 takes roots from the left: decreasing finish time")
        s.step("Reverse every payment (the transpose Gᵀ). SCCs are unchanged, but now a DFS started "
               "from the latest finisher cannot leak into another group.", phase="Transpose",
               title="Pass 2: DFS on the reversed payments", dur=3.2)
    elif event == "root2":
        st["comp"] += 1
        s.count(components=st["comp"])
        s.set("L" + U, style="active")
        s.pointer("root", "L" + U, "root", side="top")
        s.step(f"<b>{U}</b> is the unvisited account with the latest finish time, so it roots tree {st['comp']}.",
               phase=f"Pass 2: tree {st['comp']}", dur=1.6)
        s.remove("root")
    elif event == "discover2":
        if stack:
            s.set(eid(u, stack[-1]), style="chosen")      # reversed edge stack[-1] -> u in G^T
        stack.append(u)
        s.set(U, style="active")
        s.set("L" + U, style="blue")
        s.step(f"In the reversed graph, reach <b>{U}</b>: it joins component {st['comp']}.", dur=1.2,
               still=(U == "B"))
        s.set(U, style="blue")
    elif event == "finish2":
        stack.pop()
    elif event == "component":
        k = st["comp"]
        x, y, w, h = RECTS[k - 1]
        circular = len(info) > 1
        style = "red" if circular else "done"
        s.rect(f"R{k}", x, y, w, h, style=style, label=f"SCC {k}")
        inside = set(info)
        for a in inside:
            s.set(N[a], style=style)
            s.set("L" + N[a], style=style)
            for b in g.adj[a]:
                if b in inside:
                    s.set(eid(a, b), style="red")
        names = ", ".join(N[x] for x in info)
        if circular:
            msg = (f"The tree stops: every other way out leads to an earlier group. Component {k} = <b>{names}</b>, "
                   f"with <b>RM {internal_flow(g, info):,}</b> paid round in circles.")
        else:
            msg = f"<b>{names}</b> is alone: money reaches it but never comes back. Not circular."
        s.step(msg, phase=f"Pass 2: tree {k}", dur=2.4)


comps, f = strongly_connected_components(g.adj, on_step=hook)
for x in range(n):                                         # back to the original payment directions
    for y in g.adj[x]:
        s.set(eid(x, y), a=N[x], b=N[y], bend=BEND.get((N[x], N[y]), 0))
s.remove("llab", *[f"L{v}" for v in N])
flagged = [c for c in comps if len(c) > 1]
s.step(f"<b>{len(flagged)} circular groups</b> to review: A-B-C (RM 142,500), D-E-F (RM 87,500) and G-H (RM 17,800). "
       f"Account I only receives. Two DFS passes: <b>Θ(V + E)</b>.", phase="Done",
       title="Three circular payment groups flagged", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
