"""Animation trace for APPROX-VERTEX-COVER, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from approx_vertex_cover import approx_vertex_cover, load, optimal_vertex_cover  # noqa: E402

N, E = load(HERE.parent / "data" / "mall_corridors.csv")
n, m = len(N), len(E)
POS = {"ENT": (170, 190), "ATR": (430, 190), "CIN": (690, 120), "WC": (930, 190), "FDC": (690, 330),
       "LOD": (930, 460), "ATM": (430, 460), "PRK": (170, 460)}
FULL = {"ENT": "Main entrance", "ATR": "Atrium", "CIN": "Cinema", "WC": "Restrooms", "FDC": "Food court",
        "LOD": "Loading bay", "ATM": "ATM lobby", "PRK": "Car park lift"}


def eid(k):
    return f"e{k}"


s = Scene("Approximate vertex cover")
for name in N:
    s.node(name, *POS[name], name, r=32)
for k, (u, v) in enumerate(E):
    s.edge(eid(k), N[u], N[v])
s.label("lg", 1040, 130, "Junctions", size=14, weight=700)
for k, name in enumerate(N):
    s.label(f"lg{k}", 1040, 156 + k * 22, f"{name}  {FULL[name]}", size=13, style="muted")
s.label("k0", 1040, 360, "Key", size=14, weight=700)
for k, txt in enumerate(("Filled junction = camera", "Green corridor = watched", "Thick blue = picked corridor")):
    s.label(f"k{k + 1}", 1040, 386 + k * 22, txt, size=13, style="muted")
s.count(cameras=0, watched=f"0/{m}")
s.step(f"A mall's security team must watch all <b>{m} corridors</b>. A camera at a junction sees every corridor "
       f"that ends there. What is the <b>fewest cameras</b> that leave no corridor unwatched?",
       phase="Problem", title="Place cameras so every corridor is watched", dur=4.4, still=True)
s.step("That is a minimum <i>vertex cover</i>, an NP-hard problem. APPROX-VERTEX-COVER runs in linear time and "
       "promises at most <b>twice</b> the optimum: pick any unwatched corridor and put a camera at <b>both</b> ends.",
       phase="Plan", title="APPROX-VERTEX-COVER: cover both ends of any open edge", dur=4.4)

cams, watched, rounds = set(), set(), [0]


def hook(event, edge, removed):
    u, v = edge
    k = E.index(edge)
    rounds[0] += 1
    s.set(eid(k), style="active")
    s.set(N[u], style="active")
    s.set(N[v], style="active")
    s.step(f"The first corridor still unwatched is <b>{N[u]}–{N[v]}</b> ({FULL[N[u]]} to {FULL[N[v]]}). "
           f"We do not know which end the optimum uses, so take both.", phase=f"Round {rounds[0]}",
           title=f"Pick an unwatched corridor: {N[u]}–{N[v]}", dur=3.2)
    cams.update((u, v))
    for e in removed:
        watched.add(E.index(e))
        s.set(eid(E.index(e)), style="done")
    s.set(eid(k), style="blue", width=7)
    for x in (u, v):
        s.set(N[x], style="chosen")
    s.count(cameras=len(cams), watched=f"{len(watched)}/{m}")
    others = len(removed) - 1
    s.step(f"Cameras at <b>{N[u]}</b> and <b>{N[v]}</b>: {N[u]}–{N[v]} and <b>{others} more</b> corridors touching them "
           f"are now watched (green) and leave E'. The picked corridor stays blue.", dur=3.4, still=(rounds[0] == 1))


C, picked = approx_vertex_cover(n, E, on_step=hook)
opt = optimal_vertex_cover(n, E)
s.step(f"E' is empty after {len(picked)} rounds: <b>{len(C)} cameras</b> watch all {m} corridors. "
       f"The {len(picked)} blue corridors share no junction (a <i>matching</i>).",
       phase="Cover found", title=f"Approximate cover: {len(C)} cameras", dur=3.4)
s.step(f"Any valid placement needs a camera on each blue corridor, and no camera can serve two of them. "
       f"So the optimum is at least <b>{len(picked)}</b>, and ours is 2 × {len(picked)} = {len(C)} ≤ 2 × optimum.",
       phase="Why ≤ 2×", title="The matching is a lower bound", dur=4.4)

for x in range(n):
    s.set(N[x], style="blue" if x in opt else "muted")
for k in range(m):
    s.set(eid(k), style="done", width=None)
s.counters.clear()
s.count(approx=len(C), optimum=len(opt), ratio=f"{len(C) / len(opt):.2f}")
s.step(f"Brute force over all 2^{n} = {2 ** n} junction subsets finds the true optimum: <b>{len(opt)} cameras</b> at "
       f"{', '.join(sorted(N[x] for x in opt))}. No camera is needed at the busy atrium.",
       phase="Exact check", title=f"Brute-force optimum: {len(opt)} cameras", dur=4.2, still=True)

for x in range(n):
    s.set(N[x], style="done" if x in C else "muted")
for k, e in enumerate(E):
    s.set(eid(k), style="blue" if e in picked else "done", width=7 if e in picked else None)
s.step(f"APPROX-VERTEX-COVER used <b>{len(C)} cameras</b> against the optimum {len(opt)}: ratio "
       f"<b>{len(C) / len(opt):.2f}</b>, inside the guaranteed 2. It runs in <b>O(V + E)</b> time; the exact search "
       f"needs exponential time.", phase="Done", title=f"{len(C)} cameras, within {len(C) / len(opt):.2f}× of optimal",
       dur=4.8, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
