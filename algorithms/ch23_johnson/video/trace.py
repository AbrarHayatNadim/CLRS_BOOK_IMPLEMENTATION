"""Animation trace for Johnson's algorithm, driven by the real implementation's hook.
Left: the freight network (later with the extra vertex s). Right: the distance matrix D."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from johnson import INF, johnson, load, route  # noqa: E402

g = load(HERE.parent / "data" / "freight_lanes.csv")
N = g.names
n = len(N)
POS = {"PEN": (70, 300), "IPH": (150, 135), "KL": (300, 330), "KTN": (520, 200), "JB": (480, 460), "s": (190, 490)}
CW, CH, GAP = 84, 54, 6
GX, GY = 730, 150

events = []
D, Pi, h, rew = johnson(n, g.edges, on_step=lambda ev, info: events.append((ev, info)))
rows = {info["u"]: info for ev, info in events if ev == "row"}


def cx(j):
    return GX + j * (CW + GAP)


def cy(i):
    return GY + i * (CH + GAP)


def t(x):
    return "∞" if x >= INF else str(x)


def eid(u, v):
    return f"e{u}_{v}"


def sgn(x):
    return f"+{x}" if x > 0 else str(x)


s = Scene("Johnson's algorithm")
pairs = {(u, v) for u, v, _ in g.edges}
for name in N:
    s.node(name, *POS[name], name, r=30)
for u, v, w in g.edges:
    s.edge(eid(u, v), N[u], N[v], label=str(w), directed=True, bend=20 if (v, u) in pairs else 0,
           style="red" if w < 0 else None)
s.label("lg", 40, 562, "PEN Penang · IPH Ipoh · KL Kuala Lumpur · JB Johor Bahru · KTN Kuantan", size=13, style="muted")
s.step("A freight broker prices lanes between 5 hubs (RM hundreds). Red lanes are <b>negative</b>: a backhaul "
       "rebate pays more than the trip costs. Find the <b>cheapest net cost for every pair</b> of hubs.",
       phase="Problem", title="Freight costs with backhaul rebates", dur=3.6, still=True)
s.step("Dijkstra is fast but <b>wrong with negative edges</b>; Bellman-Ford from every hub is correct but slow. "
       "Johnson's trick: run Bellman-Ford <b>once</b> to make every lane non-negative, then Dijkstra from every hub.",
       phase="Plan", title="Make the weights non-negative, then use Dijkstra", dur=3.4)

# --- step 1-2: extra vertex s and Bellman-Ford ------------------------------------------------------
s.node("s", *POS["s"], "s", r=26, style="blue")
for v in range(n):
    s.edge(f"s{v}", "s", N[v], label="0", directed=True, style="blue", width=1.5)
s.count(stage="add s")
s.step("Add a new vertex <b>s</b> with a 0-cost lane to every hub. Nothing can reach s, so no new cycles appear, "
       "and every hub is reachable from s.", phase="1. Add s", title="Build G′ = G + s", dur=3.0)
hv = events[0][1]["h"]
s.label("ht", 700, 140, "Potentials h(v) = cheapest cost from s", size=16, weight=700)
for v in range(n):
    s.set(N[v], style="chosen" if hv[v] < 0 else None)
    s.box(f"h{v}", 700 + v * 96, 160, str(hv[v]), sub=N[v], w=84, h=60, style="chosen" if hv[v] < 0 else None)
s.count(stage="Bellman-Ford")
s.step(f"<b>Bellman-Ford</b> from s gives h(v) = cheapest cost from s: h(IPH) = {hv[1]} via s → JB → KL → IPH "
       f"(0 − 3 − 1). It also checks for negative cycles: none, so we can continue.",
       phase="2. Bellman-Ford", title="Potentials h(v) from one Bellman-Ford run", dur=3.4, still=True)

# --- step 3: reweight ------------------------------------------------------------------------------
s.remove("s", *[f"s{v}" for v in range(n)])
for v in range(n):
    s.set(N[v], style=None)
ki = next(k for k, (u, v, w, w2) in enumerate(rew) if (N[u], N[v]) == ("KL", "IPH"))
for k, (u, v, w, w2) in enumerate(rew):
    s.set(eid(u, v), label=str(w2), style="active" if k == ki else "blue")
u, v, w, w2 = rew[ki]
s.count(stage="reweight")
s.step(f"Reweight every lane: w′ = w + h(u) − h(v). KL → IPH: {w} + ({h[u]}) − ({h[v]}) = <b>{w2}</b>. "
       f"Now <b>all lanes are ≥ 0</b> (triangle inequality), and every u → v route shifts by the same h(u) − h(v).",
       phase="3. Reweight", title="w′(u, v) = w(u, v) + h(u) − h(v)", dur=3.6, still=True)
for u, v, w, w2 in rew:
    s.set(eid(u, v), style=None)

# --- step 4: Dijkstra from every hub ---------------------------------------------------------------
s.remove("ht", *[f"h{v}" for v in range(n)])
s.label("mt", GX - 60, GY - 46, "D: cheapest net cost (row = from, column = to)", size=16, weight=700)
for j, name in enumerate(N):
    s.label(f"ch{j}", cx(j) + CW / 2, GY - 12, f"{name} (h {h[j]})", size=13, weight=700, anchor="middle", style="muted")
    s.label(f"rh{j}", GX - 14, cy(j) + CH / 2 + 5, name, size=14, weight=700, anchor="end", style="muted")
for i in range(n):
    for j in range(n):
        s.box(f"m{i}_{j}", cx(j), cy(i), "", w=CW, h=CH, style="muted")
s.label("note", GX - 60, 504, "D[u][v] = d′(u, v) − h(u) + h(v)", size=15, style="blue")

r0 = rows[0]
for v in range(n):
    s.set(f"m0_{v}", text=t(r0["dprime"][v]), sub="d′", style="blue" if r0["dprime"][v] < INF else "muted")
s.set(N[0], style="active")
for x, _ in r0["order"][1:]:
    s.set(N[x], style="done")
for v in range(1, n):
    if r0["pi"][v] is not None:
        s.set(eid(r0["pi"][v], v), style="done")
s.count(stage="Dijkstra", runs=1)
order = " → ".join(N[x] for x, _ in r0["order"])
s.step(f"<b>Dijkstra from PEN</b> on the reweighted lanes settles hubs in order {order}. Green lanes form its "
       f"shortest-path tree; row PEN holds the reweighted costs d′ for now.", phase="4. Dijkstra × V", title="Dijkstra from every hub", dur=3.4)
for v in range(n):
    s.set(f"m0_{v}", text=t(D[0][v]), sub=None, style="chosen" if D[0][v] < INF else "muted")
s.set("note", text=f"PEN → IPH: d′ {r0['dprime'][1]} − h(PEN) {h[0]} + h(IPH) {h[1]} = {D[0][1]}")
s.step(f"Undo the reweighting: D[PEN][v] = d′ − h(PEN) + h(v). E.g. PEN → IPH = {r0['dprime'][1]} − 0 + ({h[1]}) = "
       f"<b>{D[0][1]}</b>, the real cost. No lane leads into Penang, so column PEN stays ∞.", dur=3.4)


def reset_graph():
    for u, v, _ in g.edges:
        s.set(eid(u, v), style=None)
    for x in range(n):
        s.set(N[x], style=None)


for src in range(1, n):
    reset_graph()
    for i in range(src):
        for v in range(n):
            s.set(f"m{i}_{v}", style="default" if D[i][v] < INF else "muted")
    r = rows[src]
    s.set(N[src], style="active")
    for v in range(n):
        if r["pi"][v] is not None:
            s.set(eid(r["pi"][v], v), style="done")
        s.set(f"m{src}_{v}", text=t(D[src][v]), style="chosen" if D[src][v] < INF else "muted")
    s.count(stage="Dijkstra", runs=src + 1)
    s.set("note", text="D[u][v] = d′(u, v) − h(u) + h(v)")
    neg = [N[v] for v in range(n) if D[src][v] < 0]
    extra = f" Negative entries ({', '.join(neg)}) mean the trip <b>earns</b> money." if neg and src == 2 else ""
    s.step(f"Dijkstra from <b>{N[src]}</b>, then undo the reweighting: row {N[src]} is "
           f"{', '.join(t(x) for x in D[src])}.{extra}", dur=2.4)

# --- best rebate route ----------------------------------------------------------------------------
reset_graph()
for i in range(n):
    for v in range(n):
        s.set(f"m{i}_{v}", style="done" if D[i][v] < INF else "muted")
bi, bj = min(((i, j) for i in range(n) for j in range(n) if i != j), key=lambda p: (D[p[0]][p[1]], p))
p = route(Pi, bi, bj)
for u, v, w in g.edges:
    s.set(eid(u, v), label=str(w))
for a, b in zip(p, p[1:]):
    s.set(eid(a, b), style="active")
for x in p:
    s.set(N[x], style="active")
s.set(f"m{bi}_{bj}", style="active")
s.set("note", text="Lane labels show the real costs again")
s.count(stage="done", runs=n)
s.step(f"Best deal: <b>{' → '.join(N[x] for x in p)}</b> nets <b>{D[bi][bj]}</b> (RM {-D[bi][bj] * 100} back): "
       f"{' + '.join('(' + str(w) + ')' for a, b in zip(p, p[1:]) for u, v, w in g.edges if (u, v) == (a, b))}.",
       phase="Route", title="Cheapest route earns a rebate", dur=3.4, still=True)

reset_graph()
for u, v, w, w2 in rew:
    s.set(eid(u, v), label=str(w), style="red" if w < 0 else None)
s.set(f"m{bi}_{bj}", style="done")
s.set("note", text="1 Bellman-Ford + 5 Dijkstra runs, no negative cycle")
s.step("Done: all 20 pair costs with rebates handled. Cost: one Bellman-Ford O(VE) plus V Dijkstra runs, "
       "<b>O(VE lg V)</b> with a binary heap: much faster than Floyd-Warshall's Θ(V³) on large sparse networks.",
       phase="Done", title="All-pairs net freight costs", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
