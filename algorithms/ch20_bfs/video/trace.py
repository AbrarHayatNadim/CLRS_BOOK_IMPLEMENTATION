"""Animation trace for breadth-first search, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from bfs import bfs, load, print_path  # noqa: E402

g = load(HERE.parent / "data" / "kl_rail.csv")
N = g.names
POS = {"SEN": (170, 390), "PSN": (340, 310), "MJ": (500, 220), "TTW": (430, 115), "KLCC": (720, 130),
       "HT": (600, 350), "BB": (830, 280), "TRX": (990, 370), "CSL": (800, 420)}
FULL = {"SEN": "KL Sentral", "PSN": "Pasar Seni", "MJ": "Masjid Jamek", "TTW": "Titiwangsa", "KLCC": "KLCC",
        "HT": "Hang Tuah", "BB": "Bukit Bintang", "TRX": "Tun Razak Exch.", "CSL": "Chan Sow Lin"}
QY, QW, QX0 = 490, 96, 150


def eid(a, b):
    return "e_" + "_".join(sorted((N[a], N[b])))


s = Scene("Breadth-first search")
for v, name in enumerate(N):
    s.node(name, *POS[name], name, r=30)
seen = set()
for u in range(len(N)):
    for v in g.adj[u]:
        if eid(u, v) not in seen:
            seen.add(eid(u, v))
            s.edge(eid(u, v), N[u], N[v])
s.label("lg", 1060, 112, "Stations", size=14, weight=700)
for k, name in enumerate(["SEN", "PSN", "MJ", "TTW", "KLCC", "HT", "BB", "CSL", "TRX"]):
    s.label(f"lg{k}", 1060, 138 + k * 22, f"{name}  {FULL[name]}", size=13, style="muted")
s.step("A simplified KL rail map: each line is one ride between interchange stations. "
       "From <b>KL Sentral</b>, what is the fewest number of hops to every other station?",
       phase="Problem", title="Fewest hops across KL rail interchanges", dur=3.4, still=True)

s.label("qlab", QX0, QY - 14, "Queue Q  (front on the left)", size=14, weight=700)
s.rect("qbg", QX0 - 12, QY - 4, 6 * (QW + 12) + 12, 72, style="muted")
queue_ids = []
st = {"deq": 0, "disc": 1, "stills": 0}


def layout_queue():
    for k, qid in enumerate(queue_ids):
        s.set(qid, x=QX0 + k * (QW + 12))


def hook(event, u, v, Q, d, pi):
    U = N[u]
    if event == "start":
        s.set(U, style="blue", sub="d=0")
        queue_ids.append("q" + U)
        s.box("q" + U, QX0, QY + 4, U, sub="d=0", w=QW, h=56, style="blue")
        s.count(dequeued=st["deq"], discovered=st["disc"])
        s.step("Start at <b>SEN</b> with distance 0. It is the only station in the FIFO queue.",
               phase="Initialise", title="BFS explores in rings of equal distance", dur=2.6)
    elif event == "dequeue":
        st["deq"] += 1
        s.remove("q" + U)
        queue_ids.remove("q" + U)
        layout_queue()
        s.set(U, style="active")
        s.pointer("cur", U, "u", side="top")
        s.count(dequeued=st["deq"], discovered=st["disc"])
        new = [w for w in g.adj[u] if d[w] is None]
        if new:
            s.step(f"Dequeue <b>{U}</b> (d={d[u]}). Scan its neighbours in file order for stations not yet reached.",
                   phase=f"Distance {d[u]}", dur=1.8)
        else:
            s.step(f"Dequeue <b>{U}</b>: every neighbour already has a distance, so nothing new is found.",
                   phase=f"Distance {d[u]}", dur=1.3)
    elif event == "discover":
        st["disc"] += 1
        V = N[v]
        s.set(eid(u, v), style="chosen")
        s.set(V, style="blue", sub=f"d={d[v]}")
        queue_ids.append("q" + V)
        s.box("q" + V, QX0 + (len(queue_ids) - 1) * (QW + 12), QY + 4, V, sub=f"d={d[v]}", w=QW, h=56, style="blue")
        s.count(dequeued=st["deq"], discovered=st["disc"])
        still = V in ("BB", "TTW")
        s.step(f"<b>{V}</b> is new: d = {d[u]} + 1 = <b>{d[v]}</b>, parent {U}. Enqueue it at the back, "
               f"so nearer stations are always served first.",
               dur=1.9, still=still)
    elif event == "finish":
        s.set(U, style="done")
        s.remove("cur")


src = N.index("SEN")
d, pi = bfs(g.adj, src, on_step=hook)
s.step("The queue is empty: every station has its fewest-hop distance, and the orange parent links form a "
       "<b>breadth-first tree</b>.", phase="Tree", title="The breadth-first tree", dur=2.6)

for target in ("TTW", "TRX"):
    p = print_path(pi, src, N.index(target))
    for k in range(len(p) - 1):
        s.set(eid(p[k], p[k + 1]), style="red")
    for x in p:
        s.set(N[x], style="red" if x == p[-1] else "done")
    s.step(f"PRINT-PATH follows parents back from <b>{target}</b>: "
           f"<b>{' &rarr; '.join(N[x] for x in p)}</b>, {len(p) - 1} hops.",
           phase="PRINT-PATH", title=f"Route from KL Sentral to {FULL[target]}", dur=2.8)
    for k in range(len(p) - 1):
        s.set(eid(p[k], p[k + 1]), style="chosen")
    s.set(N[p[-1]], style="done")

s.remove("qlab", "qbg")
s.step("Fewest hops from KL Sentral: <b>1</b> to PSN, HT; <b>2</b> to MJ, BB, CSL; <b>3</b> to TTW, KLCC, TRX. "
       "Each station and line was handled once: <b>O(V + E)</b>.",
       phase="Done", title="Every station's fewest-hop distance", dur=3.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
