"""Animation trace for DAG-SHORTEST-PATHS (critical path), driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from dag_shortest_paths import INF, dag_shortest_paths, load, path_to  # noqa: E402

p = load(HERE.parent / "data" / "project_tasks.csv")
N = p.names
n = len(N)
POS = {"S": (110, 300), "R": (280, 300), "B": (520, 220), "U": (520, 420), "I": (750, 320), "A": (960, 210),
       "L": (1160, 320)}
FULL = {"S": "Kick-off", "R": "Requirements", "B": "Backend ready", "U": "App UI ready", "I": "Integrated",
        "A": "Approvals", "L": "Launch"}
# (dx, dy, anchor) for the milestone name and for the d value, chosen to stay clear of edges
NAME_AT = {v: (0, -44, "middle") for v in N}
D_AT = {v: (0, 52, "middle") for v in N}
NAME_AT["U"], D_AT["U"] = (-40, -4, "end"), (-40, 16, "end")
BEND = {("S", "A"): -220, ("U", "L"): 100}
TW, TY = 100, 505


def eid(u, v):
    return f"e_{N[u]}_{N[v]}"


def dtxt(x):
    return "d ∞" if x == INF else f"d {x} · day {-x}" if x else "d 0 · day 0"


s = Scene("DAG shortest paths")
for name in N:
    s.node(name, *POS[name], name, r=30)
    x, y = POS[name]
    dx, dy, anc = NAME_AT[name]
    s.label("nm" + name, x + dx, y + dy, FULL[name], size=13, style="muted", anchor=anc)
    dx, dy, anc = D_AT[name]
    s.label("d" + name, x + dx, y + dy, "", size=14, weight=700, anchor=anc)
for u in range(n):
    for v, days in p.adj[u]:
        s.edge(eid(u, v), N[u], N[v], label=f"{days}d", directed=True, bend=BEND.get((N[u], N[v]), 0))
s.step("A bank's e-wallet launch has 10 tasks between 7 milestones (days on each arrow). "
       "Tasks run in parallel where they can. <b>Which chain of tasks fixes the launch date?</b>",
       phase="Problem", title="When can the e-wallet feature launch?", dur=3.8, still=True)

for u in range(n):
    for v, days in p.adj[u]:
        s.set(eid(u, v), label=f"−{days}")
s.step("The launch date is set by the <b>longest</b> path. Negate every duration: the longest path becomes the "
       "shortest one. Safe here, because a DAG has no cycles, so no negative cycles either.",
       phase="Transform", title="Longest path = shortest path on −days", dur=3.6)

st = {"order": None, "relaxed": 0}


def color_edges(pi, active=None, style="active"):
    tree = {(pi[v], v) for v in range(n) if pi[v] is not None}
    for u in range(n):
        for v, _ in p.adj[u]:
            s.set(eid(u, v), style="done" if (u, v) in tree else "default")
    if active:
        s.set(eid(*active), style=style)


def show_d(d):
    st["shown"] = list(d)
    for v in range(n):
        s.set("d" + N[v], text=dtxt(d[v]))


def hook(event, info, d, pi):
    if event == "order":
        st["order"] = info
        s.label("tlab", row_x(n, 0, TW), TY - 12, "Topological order (DFS finishing times, latest first)",
                size=14, weight=700)
        for k, u in enumerate(info):
            s.box("t" + N[u], row_x(n, k, TW), TY, N[u], sub=FULL[N[u]], w=TW, h=50)
        s.step("TOPOLOGICAL-SORT (a depth-first search) lists the milestones so that every task starts at a milestone "
               "<b>earlier</b> in the list than the one it ends at.", phase="Topological sort",
               title="Step 1: topologically sort the milestones", dur=3.2, still=True)
    elif event == "init":
        show_d(d)
        s.count(relaxed=0)
        s.step("INITIALIZE-SINGLE-SOURCE: kick-off S has d = 0; every other milestone starts at ∞ (not reached yet).",
               phase="Initialise", title="Step 2: one sweep in topological order", dur=2.6)
    elif event == "vertex":
        u = info
        for k, x in enumerate(st["order"]):
            s.set("t" + N[x], style="done" if st["order"].index(u) > k else "default")
        s.set("t" + N[u], style="active")
        s.set(N[u], style="active")
        color_edges(pi)
        outs = ", ".join(N[v] for v, _ in p.adj[u])
        if not p.adj[u]:
            msg = f"<b>{N[u]}</b> ({FULL[N[u]]}) has no outgoing tasks: nothing to relax."
        else:
            msg = (f"Next in order: <b>{N[u]}</b> ({FULL[N[u]]}). All tasks into it are already relaxed, so "
                   f"d({N[u]}) = {d[u]} is final. Relax its tasks to {outs}.")
        s.step(msg, phase=f"Vertex {N[u]}", dur=1.6 if p.adj[u] else 1.3)
    elif event == "relax":
        u, v, w, improved = info
        before = st["shown"][v]
        if improved:
            st["relaxed"] += 1
        show_d(d)
        color_edges(pi, (u, v), "active")
        s.set(N[v], style="blue" if improved else "default")
        s.count(relaxed=st["relaxed"])
        task = p.tasks[(u, v)]
        if improved:
            old = "∞" if before == INF else str(before)
            msg = (f"<i>{task}</i>: {d[u]} + ({w}) = <b>{d[v]}</b> beats {old}, so {N[v]} can be reached no "
                   f"earlier than <b>day {-d[v]}</b>; {N[v]}.π = {N[u]}.")
        else:
            msg = (f"<i>{task}</i>: {d[u]} + ({w}) = {d[u] + w} does not beat d({N[v]}) = {d[v]}: "
                   f"this chain finishes earlier, so it is not critical.")
        s.step(msg, dur=2.2 if improved else 2.0, still=(N[u], N[v]) == ("I", "A"))
        s.set(N[v], style="default")
        s.set(N[u], style="active")
        if v == p.adj[u][-1][0]:
            s.set(N[u], style="default")


order, d, pi = dag_shortest_paths([[(v, -days) for v, days in out] for out in p.adj], N.index("S"), on_step=hook)
crit = path_to(pi, N.index("L"))
on = set(zip(crit, crit[1:]))
for u in range(n):
    s.set("t" + N[u], style="done")
    s.set(N[u], style="done" if u in crit else "muted")
    for v, days in p.adj[u]:
        s.set(eid(u, v), style="red" if (u, v) in on else "muted", label=f"{days}d")
slack = -d[N.index("A")] - 20
s.step(f"Critical path <b>{' → '.join(N[v] for v in crit)}</b>: launch on <b>day {-d[crit[-1]]}</b>. Any delay on these "
       f"tasks delays launch; regulator approval has {slack} days of slack. One pass, Θ(V + E).",
       phase="Done", title=f"Critical path: {-d[crit[-1]]} days", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
