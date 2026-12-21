"""Animation trace for the Ford-Fulkerson method, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from ford_fulkerson import ford_fulkerson, load, min_cut, path_vertices, residual  # noqa: E402

net = load(HERE.parent / "data" / "supply_network.csv")
N = net.names
s_, t_ = N.index("PEN"), N.index("JB")
POS = {"PEN": (130, 320), "IPH": (370, 160), "KUA": (370, 480), "KL": (680, 160), "SER": (720, 320),
       "JB": (1060, 420)}
FULL = {"PEN": "Penang factory", "IPH": "Ipoh", "KUA": "Kuantan", "KL": "Kuala Lumpur", "SER": "Seremban",
        "JB": "Johor port"}
SUB_UP = {"IPH", "KL"}                                  # their names go above (roads leave below)


def sty(i, f):
    c = net.edges[i][2]
    return "done" if f[i] == c else "blue" if f[i] > 0 else "default"


def flow_view(f):
    for i, (u, v, c) in enumerate(net.edges):
        s.set(f"e{i}", a=N[u], b=N[v], label=f"{f[i]}/{c}", style=sty(i, f), bend=0, width=None)
        s.show(f"e{i}")


s = Scene("Ford-Fulkerson method")
for name in N:
    x, y = POS[name]
    s.node(name, x, y, name, r=32)
    s.label("n" + name, x, y - 46 if name in SUB_UP else y + 56, FULL[name], size=14, anchor="middle", style="muted",
            weight=600)
for i, (u, v, c) in enumerate(net.edges):
    s.edge(f"e{i}", N[u], N[v], label=f"0/{c}", directed=True)
s.label("lg1", 620, 532, "edge label = flow / capacity (truckloads per day)", size=14, weight=700)
s.label("lg2", 620, 554, "blue = carrying goods, green = full", size=13, style="muted")
s.count(flow=0, paths=0)
s.step("A factory in <b>Penang</b> ships to the <b>Johor port</b> through regional hubs. Each road can carry only so "
       "many truckloads a day. What is the <b>maximum daily throughput</b> from factory to port?",
       phase="Problem", title="Maximum truckloads from Penang to Johor", dur=3.8, still=True)
s.step("Ford-Fulkerson: start with no flow. While the <i>residual network</i> still has a path from PEN to JB with "
       "spare room, push as much as its tightest road allows along it.",
       phase="Plan", title="Push flow along augmenting paths", dur=3.2)

st = {"k": 0, "total": 0}
RES_VIEW_AT = 5                                         # show the full residual network before path 5


def residual_view(f):
    for i, (u, v, c) in enumerate(net.edges):
        both = 0 < f[i] < c
        s.set(f"e{i}", label=str(c - f[i]), style="default", bend=24 if both else 0)
        if f[i] == c:
            s.hide(f"e{i}")
        if f[i] > 0:
            s.edge(f"r{i}", N[v], N[u], label=str(f[i]), directed=True, style="muted", bend=24 if both else 0)
            s.set(f"r{i}", style="blue", width=2.5)


def arc_id(arc):
    i, d = arc
    return f"e{i}" if d > 0 else f"r{i}"


def hook(event, info, f):
    p, cf = info
    verts = [N[v] for v in path_vertices(net, s_, p)]
    k = st["k"] + 1 if event == "path" else st["k"]
    if event == "path":
        st["k"] = k
        rev = [a for a in p if a[1] < 0]
        if k == RES_VIEW_AT:
            s.count(flow=st["total"], paths=k - 1)
            residual_view(f)
            for name in N:
                s.set(name, style="default")
            s.set("lg1", text="residual network G_f: label = spare capacity c_f")
            s.set("lg2", text="grey = spare room forward, blue = reverse arc (flow that can be cancelled)")
            s.step("Look at the <b>residual network</b> after 4 paths. Full roads vanish; every road carrying flow adds "
                   "a <i>reverse arc</i>: cancelling those truckloads is also allowed.", phase="Residual network",
                   title="The residual network G_f", dur=3.6, still=True)
        for a in p:
            s.set(arc_id(a), style="red" if a[1] < 0 else "active")
        for name in N:
            s.set(name, style="active" if name in verts else "default")
        tight = [a for a in p if residual(net, f, a)[1] == cf]
        i0, d0 = tight[0]
        u0, v0, _ = net.edges[i0]
        road = f"{N[u0]}→{N[v0]}" if d0 > 0 else f"the reverse arc {N[v0]}→{N[u0]}"
        if rev:
            i, _ = rev[0]
            u, v, _ = net.edges[i]
            msg = (f"DFS finds <b>{' → '.join(verts)}</b> using the red reverse arc {N[v]}→{N[u]}: cancel {cf} "
                   f"truckloads planned {N[u]}→{N[v]}, so {N[u]} sends them on another road. c_f(p) = <b>{cf}</b>.")
        elif k == 1:
            msg = (f"DFS from PEN tries its roads in file order and reaches JB by <b>{' → '.join(verts)}</b>. "
                   f"The tightest road is {road}, so c_f(p) = <b>{cf}</b>.")
        else:
            msg = f"Path {k}: <b>{' → '.join(verts)}</b>, bottleneck {road}: c_f(p) = <b>{cf}</b>."
        s.count(flow=st["total"], paths=k - 1)
        s.step(msg, phase=f"Path {k}", title="Find an augmenting path (depth-first)", dur=3.4 if rev else 2.6 if k <= 2 else 2.0,
               still=bool(rev))
    elif event == "augment":
        st["total"] += cf
        for i in range(len(net.edges)):
            s.remove(f"r{i}")
        flow_view(f)
        s.set("lg1", text="edge label = flow / capacity (truckloads per day)")
        s.set("lg2", text="blue = carrying goods, green = full")
        for name in N:
            s.set(name, style="default")
        full = [f"{N[u]}→{N[v]}" for i, (u, v, c) in enumerate(net.edges) if f[i] == c and any(a[0] == i for a in p)]
        s.count(flow=st["total"], paths=k)
        tail = f" Now full: {', '.join(full)}." if full else ""
        s.step(f"AUGMENT: add <b>{cf}</b> along the path (subtract on reverse arcs). Throughput is now "
               f"<b>{st['total']}</b> truckloads a day.{tail}", phase=f"Path {k}", title="Push flow along the path",
               dur=2.2 if k <= 2 else 1.7)


value, f, aug = ford_fulkerson(net, s_, t_, on_step=hook)
S, cut = min_cut(net, f, s_)
s.rect("S", 62, 96, 400, 470, style="blue", label="S = reachable from PEN in G_f")
s.set("lg2", text="blue = carrying goods, green = full, red = cut road (full, leaves S)")
for name in N:
    s.set(name, style="blue" if N.index(name) in S else "default")
for i in range(len(net.edges)):
    if i in cut:
        s.set(f"e{i}", style="red")
s.step(f"DFS can no longer reach JB: from PEN only <b>{{{', '.join(N[v] for v in sorted(S))}}}</b> are reachable in "
       f"G_f. The red roads leaving this set are all full, and their capacities sum to "
       f"<b>{sum(net.edges[i][2] for i in cut)}</b>.", phase="Stop", title="No augmenting path left: a minimum cut",
       dur=3.6)
for name in N:
    s.set(name, style="done" if N.index(name) in S else "default")
s.step(f"Maximum throughput <b>{value} truckloads a day</b> after {len(aug)} augmenting paths. It equals the capacity "
       f"of the cut IPH→KL + KUA→JB + KUA→SER = 7 + 6 + 3: to ship more, widen one of those roads.",
       phase="Done", title="Maximum flow = minimum cut = 16", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
