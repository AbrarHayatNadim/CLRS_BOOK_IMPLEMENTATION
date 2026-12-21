"""Animation trace for topological sort, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from topological_sort import load, topological_sort  # noqa: E402

g = load(HERE.parent / "data" / "etl_jobs.csv")
N = g.names
n = len(N)
CEN = {"core_ext": (120, 140), "card_ext": (120, 260), "fx_rates": (120, 400), "clean_txn": (370, 200),
       "gl_post": (630, 130), "risk": (630, 290), "aml": (630, 420), "mis_rpt": (880, 210), "dashboard": (1120, 300)}
BW, BH = 124, 56
LW, LY = 118, 494


def eid(u, v):
    return f"e_{N[u]}_{N[v]}"


s = Scene("Topological sort")
for name in N:
    x, y = CEN[name]
    s.box(name, x - BW / 2, y - BH / 2, name, sub=" ", w=BW, h=BH)
for u in range(n):
    for v in g.adj[u]:
        s.edge(eid(u, v), N[u], N[v], directed=True)
s.step("A bank's nightly ETL batch has 9 jobs. An arrow <i>A &rarr; B</i> means B needs A's output. "
       "In what order can the scheduler run them so <b>no job starts before its inputs exist</b>?",
       phase="Problem", title="Order a bank's nightly ETL jobs", dur=3.6, still=True)
s.label("llab", row_x(n, 0, LW, 10), LY - 12, "Run order (each finished job goes on the FRONT of the list)", size=14, weight=700)
s.step("Plan: run depth-first search. A job finishes only after everything that depends on it has finished, "
       "so putting each finished job at the <b>front</b> of a list yields a valid order.",
       phase="Plan", title="DFS, then list jobs by decreasing finish time", dur=3.0)
order_ids = []
cnt = {"done": 0}
stack = []


def place_list():
    for k, lid in enumerate(order_ids):
        s.set(lid, x=row_x(n, k, LW, 10))


def hook(event, u, v, order, d, f):
    U = N[u]
    s.count(time=max(d + f), listed=len(order))
    if event == "discover":
        if stack:                                            # the tree edge that led here
            s.set(eid(stack[-1], u), style="chosen")
        stack.append(u)
        s.set(U, style="active", sub=f"d = {d[u]}")
        s.step(f"Start DFS-VISIT on <b>{U}</b> at time {d[u]}; first follow the jobs that need its output.",
               phase="Discover", dur=1.4)
        s.set(U, style="blue")
    elif event == "seen":
        V = N[v]
        s.set(eid(u, v), style="blue")
        s.step(f"<i>{U}</i> &rarr; <b>{V}</b>: {V} already finished and sits in the list, so it will run after {U}. Nothing to do.",
               phase="Already done", dur=1.8, still=(U == "risk"))
    elif event == "finish":
        cnt["done"] += 1
        stack.pop()
        s.set(U, style="done", sub=f"{d[u]} / {f[u]}")
        order_ids.insert(0, "L" + U)
        s.box("L" + U, row_x(n, 0, LW, 10), LY + 6, U, sub=f"f = {f[u]}", w=LW, h=52, style="chosen")
        place_list()
        s.step(f"Everything downstream of <b>{U}</b> is finished, so {U} finishes at time <b>{f[u]}</b> "
               f"and goes on the front of the list.", phase="Finish", dur=1.6, still=(U == "clean_txn"))
        s.set("L" + U, style="done")


order, d, f = topological_sort(g.adj, on_step=hook)

# Final picture: line the jobs up in the computed order; every arrow now points right.
s.remove("llab", *[f"L{N[v]}" for v in order])
pos = {v: k for k, v in enumerate(order)}
BELOW = {("clean_txn", "risk"), ("clean_txn", "gl_post"), ("risk", "mis_rpt")}   # arcs drawn under the row
for k, v in enumerate(order):
    s.set(N[v], x=row_x(n, k, 108, 24), y=330, w=108, style="done")
for u in range(n):
    for v in g.adj[u]:
        gap = pos[v] - pos[u]
        s.set(eid(u, v), style="chosen", bend=0 if gap == 1 else -(40 + 26 * gap) * (-1 if (N[u], N[v]) in BELOW else 1))
s.label("arrow", 640, 520, "every arrow points left to right: all dependencies are met", size=16, style="done",
        anchor="middle", weight=700)
s.step("Run order: <b>" + ", ".join(N[v] for v in order) + "</b>. Every arrow points right, "
       "so each job runs after its inputs. Total work <b>Θ(V + E)</b>.", phase="Done",
       title="A valid nightly run order", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
