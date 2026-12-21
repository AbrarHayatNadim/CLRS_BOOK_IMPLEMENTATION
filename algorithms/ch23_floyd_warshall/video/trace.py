"""Animation trace for Floyd-Warshall, driven by the real implementation's hook.
Left: the warehouse road graph. Right: D as a grid; each cell also shows its predecessor pi."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from floyd_warshall import INF, floyd_warshall, load, path  # noqa: E402

g = load(HERE.parent / "data" / "warehouse_routes.csv")
N = g.names
n = len(N)
W = g.weight_matrix()
POS = {"PKG": (80, 300), "SA": (260, 140), "BGI": (330, 310), "NLI": (520, 300), "KLIA": (260, 470)}
FULL = {"PKG": "Port Klang", "SA": "Shah Alam", "BGI": "Bangi", "NLI": "Nilai", "KLIA": "KLIA cargo"}
CW, CH, GAP = 88, 60, 6
GX, GY = 700, 150

events = []


def hook(ev, info):
    events.append((ev, {k: ([r[:] for r in v] if k in ("D", "Pi") else v) for k, v in info.items()}))


D, Pi, updates = floyd_warshall(W, on_step=hook)


def cx(j):
    return GX + j * (CW + GAP)


def cy(i):
    return GY + i * (CH + GAP)


def t(x):
    return "∞" if x >= INF else str(x)


def ptxt(p):
    return "π –" if p is None else f"π {N[p]}"


def eid(u, v):
    return f"e{u}_{v}"


s = Scene("Floyd-Warshall")
pairs = {(u, v) for u, v, _ in g.edges}
for name in N:
    s.node(name, *POS[name], name, r=31)
for u, v, w in g.edges:
    s.edge(eid(u, v), N[u], N[v], label=str(w), directed=True, bend=20 if (v, u) in pairs else 0)
s.label("lg", 40, 540, "PKG Port Klang · SA Shah Alam · BGI Bangi", size=13, style="muted")
s.label("lg2", 40, 562, "NLI Nilai · KLIA KLIA cargo hub", size=13, style="muted")
s.step("A logistics firm runs trucks between <b>5 warehouses</b>. Arrows are one-way truck routes with minutes. "
       "Planners need the <b>fastest time and the route</b> for every pair of warehouses.",
       phase="Problem", title="Warehouse travel-time matrix", dur=3.6, still=True)

s.label("mt", GX - 60, GY - 46, "D(0) = W and Π(0)", size=17, weight=700)
for j, name in enumerate(N):
    s.label(f"ch{j}", cx(j) + CW / 2, GY - 12, name, size=14, weight=700, anchor="middle", style="muted")
    s.label(f"rh{j}", GX - 14, cy(j) + CH / 2 + 5, name, size=14, weight=700, anchor="end", style="muted")
D0, P0 = events[0][1]["D"], events[0][1]["Pi"]
for i in range(n):
    for j in range(n):
        s.box(f"m{i}_{j}", cx(j), cy(i), t(D0[i][j]), sub=ptxt(P0[i][j]), w=CW, h=CH,
              style="muted" if D0[i][j] >= INF else None)
s.label("note", GX - 60, 500, "row = from, column = to;  π = last stop before the column warehouse", size=15, style="blue")
s.count(round="–", updates=0)
s.step("Start with direct routes only: <b>D(0) = W</b>. Each cell also stores π, the stop just before the destination, "
       "so the route can be rebuilt later.", phase="Initialise", title="D holds times, Π holds routes", dur=3.2)


def base_styles():
    for i in range(n):
        for j in range(n):
            s.set(f"m{i}_{j}", style="muted" if s.el[f"m{i}_{j}"]["text"] == "∞" else "default")
    for u, v, _ in g.edges:
        s.set(eid(u, v), style="default")
    for name in N:
        s.set(name, style="default")


def round_styles(k):
    base_styles()
    for x in range(n):
        s.set(f"m{k}_{x}", style="blue")
        s.set(f"m{x}_{k}", style="blue")
    s.set(N[k], style="blue")


DETAIL = {(0, 0), (0, 1), (1, 0), (2, 2)}      # (round, n-th improvement) shown one by one
ups = {}
for ev, info in events:
    if ev == "update":
        ups.setdefault(info["k"], []).append(info)
rounds = [info for ev, info in events if ev == "round"]
total = 0
for k in range(n):
    K = N[k]
    round_styles(k)
    s.set("mt", text=f"Round k = {K}: may stop over at {K}")
    s.set("note", text=f"d[i][j] = min( d[i][j],  d[i][{K}] + d[{K}][j] )")
    s.count(round=K, updates=total)
    lst = ups.get(k, [])
    if k == 0:
        s.step(f"Round 1 allows <b>{K}</b> as a stop-over. Only its row (trips out of {K}) and column (trips into {K}) "
               f"are needed: a cell improves if going through {K} is faster.",
               phase=f"k = {K}", title="Allow one more warehouse as a stop-over", dur=3.4)
    for idx, u in enumerate(lst):
        i, j = u["i"], u["j"]
        detail = (k, idx) in DETAIL
        if detail:
            round_styles(k)
            s.set(f"m{i}_{k}", style="active")
            s.set(f"m{k}_{j}", style="active")
            s.set(N[i], style="active")
            s.set(N[j], style="active")
            for a, b in zip(path(u["Pi"], i, k), path(u["Pi"], i, k)[1:]):
                s.set(eid(a, b), style="active")
            for a, b in zip(path(u["Pi"], k, j), path(u["Pi"], k, j)[1:]):
                s.set(eid(a, b), style="active")
        total += 1
        s.set(f"m{i}_{j}", text=t(u["new"]), sub=ptxt(u["Pi"][i][j]), style="chosen")
        if detail:
            s.count(round=K, updates=total)
            if u["old"] < INF:
                why = (f"beats the old {u['old']} min route: a better route <b>replaces</b> a worse one. "
                       f"π becomes {K}'s π: <b>{ptxt(u['Pi'][i][j])}</b>.")
            else:
                why = f"better than ∞: update the cell and copy π from {K}'s row: <b>{ptxt(u['Pi'][i][j])}</b>."
            s.step(f"{N[i]} → {K} ({u['D'][i][k]}) + {K} → {N[j]} ({u['D'][k][j]}) = <b>{u['new']}</b>, {why}",
                   dur=3.4, still=(k == 0 and idx == 0))
            round_styles(k)
            for x in lst[:idx + 1]:
                s.set(f"m{x['i']}_{x['j']}", style="chosen")
    if k >= 1:
        changed = [x for idx, x in enumerate(lst) if (k, idx) not in DETAIL]
        for x in lst:
            s.set(f"m{x['i']}_{x['j']}", style="chosen")
        s.count(round=K, updates=total)
        names_ch = ", ".join(f"{N[x['i']]}→{N[x['j']]} {x['new']}" for x in changed)
        if k == 1:
            msg = (f"The rest of round {K} works the same way: also {names_ch}. Each round touches all n² cells, "
                   f"so Floyd-Warshall is Θ(n³).")
        elif k == 2:
            msg = f"Round <b>{K}</b> also improves {names_ch}: Bangi sits in the middle of the network."
        else:
            msg = f"Round <b>{K}</b> ({len(lst)} improvements): {names_ch}."
            if k == 3:
                msg += " Trips into KLIA now go through Nilai."
            if k == 4:
                msg += " Nilai's only way out is via the KLIA hub, so its row fills in last."
        s.step(msg, phase=f"k = {K}", dur=3.4, still=(k == 3))

# --- reading a route back from Pi -------------------------------------------------------------
base_styles()
for i in range(n):
    for j in range(n):
        s.set(f"m{i}_{j}", style="done")
src, dst = N.index("PKG"), N.index("KLIA")
route = path(Pi, src, dst)
for j in route[1:]:
    s.set(f"m{src}_{j}", style="active")
for a, b in zip(route, route[1:]):
    s.set(eid(a, b), style="active")
for v in route:
    s.set(N[v], style="active")
s.set("mt", text="Final D and Π")
s.set("note", text="Route = follow π back along row PKG:  KLIA ← NLI ← BGI ← SA ← PKG")
s.count(round="done", updates=total)
s.step(f"To rebuild PKG → KLIA, read row PKG backwards: π at KLIA is NLI, at NLI is BGI, at BGI is SA, at SA is PKG. "
       f"Route <b>{' → '.join(N[v] for v in route)}</b>, {D[src][dst]} min.",
       phase="Route", title="Rebuild a route from the predecessor matrix", dur=3.6, still=True)
for u, v, _ in g.edges:
    s.set(eid(u, v), style="default")
for v in route:
    s.set(N[v], style="default")
for j in route[1:]:
    s.set(f"m{src}_{j}", style="done")
s.set("note", text="Improvements per round: " + ", ".join(f"{N[k]} {c}" for k, c in enumerate(updates)))
s.step(f"Done: a full travel-time matrix plus every route, e.g. PKG → KLIA <b>{D[src][dst]} min</b> (the direct road takes "
       f"{W[src][dst]}). <b>{n} rounds × {n * n} cells</b>: Θ(n³) time, Θ(n²) space.",
       phase="Done", title="All warehouse travel times and routes", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
