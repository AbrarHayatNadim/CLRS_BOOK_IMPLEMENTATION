"""Animation trace for depth-first search, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from dfs import BACK, CROSS, FORWARD, TREE, cycles, dfs, load  # noqa: E402

g = load(HERE.parent / "data" / "imports.csv")
N = g.names
CEN = {"app": (520, 125), "scheduler": (1010, 125), "api": (300, 215), "report": (800, 215),
       "auth": (140, 310), "db": (520, 310), "config": (140, 420), "utils": (370, 420), "models": (770, 420)}
BW, BH = 124, 56
SY, SW, SX0 = 490, 104, 150
BEND = {("db", "models"): 26, ("models", "db"): 26}
STYLE = {TREE: "chosen", BACK: "red", FORWARD: "blue", CROSS: "muted"}
SHORT = {BACK: "back", FORWARD: "fwd", CROSS: "cross"}


def eid(u, v):
    return f"e_{N[u]}_{N[v]}"


s = Scene("Depth-first search")
for name in N:
    x, y = CEN[name]
    s.box(name, x - BW / 2, y - BH / 2, name, sub=" ", w=BW, h=BH)
for u in range(len(N)):
    for v in g.adj[u]:
        s.edge(eid(u, v), N[u], N[v], directed=True, bend=BEND.get((N[u], N[v]), 0))
s.label("lg", 960, 300, "Edge types", size=14, weight=700)
for k, (txt, st_) in enumerate([("tree: first visit", "chosen"), ("back: circular import!", "red"),
                                ("forward: shortcut to a descendant", "blue"), ("cross: to a finished branch", "muted")]):
    s.label(f"lg{k}", 960, 326 + k * 24, txt, size=13, style=st_, weight=700)
s.step("A payment-reconciliation service has 9 modules; an arrow means <i>imports</i>. "
       "Circular imports break start-up. Which modules import each other in a loop?",
       phase="Problem", title="Find circular imports between modules", dur=3.4, still=True)
s.label("slab", SX0, SY - 14, "Recursion stack (open modules, deepest on the right)", size=14, weight=700)
stack = []
st = {"time": 0, "stills": set()}
n_back = 0


def hook(event, u, v, kind, res):
    global n_back
    U = N[u]
    s.count(time=max(res.d + res.f))
    if event == "root":
        if u != 0:
            s.step(f"The outer loop of DFS moves on to the next unvisited module, <b>{U}</b>, and starts a new tree.",
                   phase="New tree", dur=2.0)
    elif event == "discover":
        stack.append(U)
        s.box("s" + U, SX0 + (len(stack) - 1) * (SW + 10), SY + 4, U, w=SW, h=48, style="blue")
        s.set(U, style="active", sub=f"d = {res.d[u]}")
        p = res.pi[u]
        how = f"follow the import from <i>{N[p]}</i> to " if p is not None else "start at "
        s.step(f"{how[0].upper() + how[1:]}<b>{U}</b>: discovered at time <b>{res.d[u]}</b>. "
               f"Go deeper before trying anything else.", phase="Discover", title="Go as deep as possible, then back up",
               dur=1.6, still=(U == "config"))
        s.set(U, style="blue")
    elif event == "edge":
        V = N[v]
        s.set(eid(u, v), style=STYLE[kind])
        if kind != TREE:
            s.set(eid(u, v), label=SHORT[kind])
            if kind == BACK:
                n_back += 1
                s.set(V, style="red")
                s.count(back_edges=n_back)
                msg = (f"<i>{U}</i> imports <b>{V}</b>, which is still open on the stack: a <b>back edge</b>. "
                       f"That closes a loop, so this is a circular import.")
            elif kind == FORWARD:
                msg = (f"<i>{U}</i> &rarr; <b>{V}</b>: {V} is already finished and was discovered after {U} "
                       f"(d {res.d[u]} &lt; {res.d[v]}), a <b>forward edge</b> to a descendant. No loop.")
            else:
                msg = (f"<i>{U}</i> &rarr; <b>{V}</b>: {V} finished in another branch "
                       f"(f = {res.f[v]} &lt; d = {res.d[u]}), a <b>cross edge</b>. No loop.")
            s.step(msg, phase=kind.capitalize() + " edge", dur=2.4 if kind == BACK else 2.0,
                   still=(kind == BACK and n_back == 1))
            if kind == BACK:
                s.set(V, style="blue")
    elif event == "finish":
        stack.remove(U)
        s.remove("s" + U)
        s.set(U, style="done", sub=f"{res.d[u]} / {res.f[u]}")
        s.step(f"All imports of <b>{U}</b> explored: it finishes at time <b>{res.f[u]}</b> and leaves the stack.",
               phase="Finish", dur=1.2)


res = dfs(g.adj, on_step=hook)
cyc = cycles(res)
for c in cyc:
    for a, b in zip(c, c[1:]):
        s.set(eid(a, b), style="red")
    for x in c:
        s.set(N[x], style="red")
s.remove("slab")
txt = "; ".join(" &rarr; ".join(N[x] for x in c) for c in cyc)
s.step(f"Two back edges, so two circular imports: <b>{txt}</b>. Each loop is read off the tree path. "
       f"Total work: <b>Θ(V + E)</b>.", phase="Done", title="Two circular imports found", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
