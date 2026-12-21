"""Animation trace for the Edmonds-Karp algorithm, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from edmonds_karp import edmonds_karp, load, min_cut, path_vertices, residual  # noqa: E402

net = load(HERE.parent / "data" / "fibre_links.csv")
N = net.names
s_, t_ = N.index("CYB"), N.index("JHB")
POS = {"CYB": (110, 330), "KL": (330, 170), "PTJ": (330, 490), "SRB": (540, 330), "KTN": (640, 240),
       "SGT": (880, 170), "MLK": (780, 490), "JHB": (1080, 360)}
FULL = {"CYB": "Cyberjaya DC", "KL": "KL exchange", "PTJ": "Putrajaya", "SRB": "Seremban", "KTN": "Kuantan",
        "SGT": "Segamat", "MLK": "Melaka", "JHB": "Johor DC"}
INF = float("inf")


def sty(i, f):
    c = net.edges[i][2]
    return "done" if f[i] == c else "blue" if f[i] > 0 else "default"


s = Scene("Edmonds-Karp algorithm")
for name in N:
    x, y = POS[name]
    s.node(name, x, y, name, r=32)
    if name == "JHB":
        s.label("n" + name, x + 42, y + 5, FULL[name], size=14, style="muted", weight=600)
    else:
        s.label("n" + name, x, y - 44, FULL[name], size=14, anchor="middle", style="muted", weight=600)
for i, (u, v, c) in enumerate(net.edges):
    s.edge(f"e{i}", N[u], N[v], label=f"0/{c}", directed=True)
s.label("lg1", 860, 530, "edge label = flow / capacity (Gbit/s)", size=14, weight=700)
s.label("lg2", 860, 552, "blue = carrying, green = full; d = BFS level", size=13, style="muted")
s.count(throughput=0, paths=0)
s.step("A bank replicates data from its <b>Cyberjaya</b> data centre to a backup site in <b>Johor</b> over leased "
       "fibre links (Gbit/s). What is the <b>maximum replication throughput</b>, and which links cap it?",
       phase="Problem", title="Maximum throughput between two data centres", dur=3.8, still=True)
s.step("Edmonds-Karp is Ford-Fulkerson with one rule: always augment along a <b>shortest</b> path in the residual "
       "network (fewest links), found by breadth-first search.", phase="Plan",
       title="Ford-Fulkerson with shortest augmenting paths", dur=3.4)

st = {"k": 0, "total": 0, "prev_len": None}


def show_levels(dist):
    for v, name in enumerate(N):
        s.set(name, sub=(f"d = {int(dist[v])}" if dist[v] != INF else None))


def hook(event, info, f):
    p, cf, dist = info
    verts = [N[v] for v in path_vertices(net, s_, p)]
    if event == "path":
        st["k"] += 1
        k = st["k"]
        show_levels(dist)
        s.count(throughput=st["total"], paths=k - 1)
        if k == 1:
            for name in N:
                s.set(name, style="blue" if dist[N.index(name)] != INF else "default")
            s.step("BFS from CYB labels each site with its level d, the fewest links needed to reach it in G_f. "
                   "It stops as soon as JHB gets a level.", phase="Path 1", title="Breadth-first search in G_f", dur=3.0)
        for name in N:
            s.set(name, style="active" if name in verts else "default")
        for i, d in p:
            u, v, _ = net.edges[i]
            if d > 0:
                s.set(f"e{i}", style="active")
            else:
                s.edge(f"r{i}", N[v], N[u], label=f"cancel {cf}", directed=True, style="red", bend=34)
                s.set(f"e{i}", style="muted", label="")
        tight = [a for a in p if residual(net, f, a)[1] == cf][0]
        tu, tv, _ = net.edges[tight[0]]
        road = f"{N[tu]}→{N[tv]}" if tight[1] > 0 else f"reverse arc {N[tv]}→{N[tu]}"
        L, prev = len(p), st["prev_len"]
        if any(d < 0 for _, d in p):
            i = [i for i, d in p if d < 0][0]
            u, v, _ = net.edges[i]
            msg = (f"BFS now needs <b>{L} links</b>: {' → '.join(verts)}. The path takes the red reverse arc "
                   f"{N[v]}→{N[u]}, cancelling {cf} Gbit/s that path 3 sent on {N[u]}→{N[v]}. c_f(p) = <b>{cf}</b>.")
        elif prev is not None and L > prev:
            msg = (f"No 3-link path is left, so BFS finds JHB at level <b>{L}</b>: {' → '.join(verts)}. Distances "
                   f"in G_f never shrink (CLRS Lemma 24.7), which caps the run at O(VE) augmentations.")
        else:
            msg = (f"Shortest path ({L} links): <b>{' → '.join(verts)}</b>. Its tightest link is {road}, "
                   f"so c_f(p) = <b>{cf} Gbit/s</b>.")
        st["prev_len"] = L
        s.step(msg, phase=f"Path {k}", title="Augment along a shortest path", dur=3.6 if L > 3 else 2.8,
               still=(k >= 3))
    elif event == "augment":
        st["total"] += cf
        for i in range(len(net.edges)):
            s.remove(f"r{i}")
        for i, (u, v, c) in enumerate(net.edges):
            s.set(f"e{i}", label=f"{f[i]}/{c}", style=sty(i, f))
        for name in N:
            s.set(name, style="default", sub=None)
        full = [f"{N[u]}→{N[v]}" for i, (u, v, c) in enumerate(net.edges) if f[i] == c and any(a[0] == i for a in p)]
        s.count(throughput=st["total"], paths=st["k"])
        s.step(f"Push <b>{cf}</b> along the path. Throughput is now <b>{st['total']} Gbit/s</b>."
               + (f" Saturated: {', '.join(full)}." if full else ""), phase=f"Path {st['k']}", dur=2.2)


value, f, aug = edmonds_karp(net, s_, t_, on_step=hook)
S, cut = min_cut(net, f, s_)
for name in N:
    s.set(name, style="blue" if N.index(name) in S else "default")
for i in cut:
    s.set(f"e{i}", style="red")
cut_txt = " + ".join(f"{N[net.edges[i][0]]}→{N[net.edges[i][1]]} {net.edges[i][2]}" for i in cut)
s.set("lg2", text="blue sites = S, red = links leaving S")
s.step(f"BFS can no longer reach JHB. The sites it does reach form S = {{{', '.join(N[v] for v in sorted(S))}}}; "
       f"every link leaving S is full: <b>{cut_txt}</b>.", phase="Stop", title="No path left: read off the minimum cut",
       dur=3.8)
for name in N:
    s.set(name, style="done" if N.index(name) in S else "default")
s.set("lg2", text="green sites = S, red = links leaving S")
s.step(f"Maximum replication throughput: <b>{value} Gbit/s</b> after {len(aug)} shortest augmenting paths, equal to "
       f"the minimum cut {cut_txt} = {value}. Upgrading any other link would not help.",
       phase="Done", title="Maximum flow = minimum cut = 8 Gbit/s", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
