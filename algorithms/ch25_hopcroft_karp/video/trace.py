"""Animation trace for the Hopcroft-Karp algorithm, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from hopcroft_karp import INF, hopcroft_karp, load  # noqa: E402

inst = load(HERE.parent / "data" / "applications.csv")
S, P = inst.students, inst.projects
nl, nr = len(S), len(P)
TOPIC = {"P1": "fraud detection ML", "P2": "credit-risk model", "P3": "payments blockchain", "P4": "robo-advisor",
         "P5": "bank chatbot (NLP)", "P6": "ESG data pipeline"}
ROWS = [128, 210, 292, 374, 456, 538]
LX, RX, BW, BH = 330, 790, 160, 54
pairs = list(dict.fromkeys(inst.pairs))


def eid(l, r):
    return f"e{l}_{r}"


def lid(l):
    return "L" + S[l]


def rid(r):
    return "R" + P[r]


s = Scene("Hopcroft-Karp algorithm")
for k, name in enumerate(S):
    s.box(lid(k), LX, ROWS[k] - BH / 2, name, w=BW, h=BH)
    s.label("yl" + name, LX - 14, ROWS[k] + 5, "", size=13, anchor="end", style="blue", weight=700)
for k, name in enumerate(P):
    s.box(rid(k), RX, ROWS[k] - BH / 2, name, sub=TOPIC[name], w=BW, h=BH)
    s.label("yr" + name, RX + BW + 14, ROWS[k] + 5, "", size=13, style="blue", weight=700)
s.label("hl", LX + BW / 2, 88, "Students (L)", size=15, weight=700, anchor="middle")
s.label("hr", RX + BW / 2, 88, "Project slots (R)", size=15, weight=700, anchor="middle")
for l, r in pairs:
    s.edge(eid(l, r), lid(l), rid(r))
s.count(placed=0, phase=0)
s.step("Six final-year students applied to supervised project slots (one student per slot). A line is an "
       "application. Place <b>as many students as possible</b> in slots they applied for.",
       phase="Problem", title="Place students in project slots", dur=3.8, still=True)
s.step("Hopcroft-Karp works in <b>phases</b>. Each phase finds many shortest augmenting paths at once, all "
       "vertex-disjoint, and flips them together. Only O(√V) phases are needed.",
       phase="Plan", title="Many shortest augmenting paths per phase", dur=3.4)

st = {"phase": 0}


def matched_view(ml):
    for l, r in pairs:
        s.set(eid(l, r), a=lid(l), b=rid(r), directed=False, style="done" if ml[l] == r else "default")
    for l in range(nl):
        s.set(lid(l), style="done" if ml[l] != -1 else "default")
        s.set("yl" + S[l], text="")
    for r in range(nr):
        s.set(rid(r), style="done" if r in ml else "default")
        s.set("yr" + P[r], text="")


def hook(event, info, ml, mr):
    if event == "layers":
        st["phase"] += 1
        k = st["phase"]
        paths, layer_l, layer_r, q = info
        for l in range(nl):
            s.set("yl" + S[l], text=f"layer {layer_l[l]}" if layer_l[l] <= q else "")
            s.set(lid(l), style="blue" if layer_l[l] <= q else "muted")
        for r in range(nr):
            s.set("yr" + P[r], text=f"layer {layer_r[r]}" if layer_r[r] <= q else "")
            free_end = mr[r] == -1 and layer_r[r] == q
            s.set(rid(r), style="chosen" if free_end else "blue" if layer_r[r] < q or (layer_r[r] == q and mr[r] == -1)
                  else "muted")
        for l, r in pairs:
            if ml[l] == r:                                       # matched edge: R -> L in G_M
                inH = layer_r[r] <= q and layer_l[l] == layer_r[r] + 1
                s.set(eid(l, r), a=rid(r), b=lid(l), directed=True, style="done" if inH else "muted")
            else:                                                # unmatched edge: L -> R in G_M
                inH = layer_l[l] != INF and layer_r[r] == layer_l[l] + 1 and layer_r[r] <= q
                s.set(eid(l, r), a=lid(l), b=rid(r), directed=True, style="blue" if inH else "muted")
        free = [S[l] for l in range(nl) if ml[l] == -1]
        if k == 1:
            msg = ("Phase 1: nobody is placed, so every student is free (layer 0). BFS along unmatched edges reaches "
                   f"free slots at layer <b>{q}</b>: the shortest augmenting paths have length {q}.")
        else:
            msg = (f"Phase {k}: BFS from the free students ({', '.join(free)}) alternates unmatched edges (blue, L→R) "
                   f"and matched edges (green, R→L). The first free slot (orange) appears at layer <b>{q}</b>.")
        s.count(placed=sum(1 for x in ml if x != -1), phase=k)
        s.step(msg, phase=f"Phase {k}: BFS", title="Layered graph H of shortest augmenting paths", dur=3.6,
               still=(k == 2))
        for p in paths:
            for j, x in enumerate(p):
                s.set(lid(x) if j % 2 == 0 else rid(x), style="active")
            for j in range(len(p) - 1):
                l, r = (p[j], p[j + 1]) if j % 2 == 0 else (p[j + 1], p[j])
                s.set(eid(l, r), style="active" if j % 2 == 0 else "red")
        txt = "; ".join(" → ".join(S[x] if j % 2 == 0 else P[x] for j, x in enumerate(p)) for p in paths)
        if k == 1:
            msg = (f"DFS in Hᵀ from each free slot, deleting what it visits, finds {len(paths)} disjoint paths: "
                   f"<b>{txt}</b>. That set is <i>maximal</i> (no other length-1 path avoids them), not maximum.")
        elif len(paths) > 1:
            msg = f"{len(paths)} vertex-disjoint paths of length {q}, found in one O(E) pass: <b>{txt}</b>."
        else:
            msg = (f"One path of length {q}: <b>{txt}</b>. Red edges are current placements that will be "
                   f"given up; orange ones are taken instead.")
        s.step(msg, phase=f"Phase {k}: DFS", title="A maximal set of vertex-disjoint shortest paths", dur=3.8,
               still=(k == 3))
    else:
        matched_view(ml)
        k = st["phase"]
        n = sum(1 for x in ml if x != -1)
        s.count(placed=n, phase=k)
        s.step(f"M = M ⊕ (P₁ ∪ … ∪ P_k): along every path, unmatched edges join M and matched ones leave it. "
               f"Each path places one more student: <b>{n} of {nl}</b> placed.", phase=f"Phase {k}: flip",
               title="Flip all paths of the phase at once", dur=2.6)


M, phases = hopcroft_karp(nl, nr, pairs, on_step=hook)
s.step(f"No student is free, so the next BFS finds no augmenting path and the algorithm stops: "
       f"<b>all {len(M)} students placed in {len(phases)} phases</b> "
       f"(path lengths {', '.join(str(len(ph[0]) - 1) for ph in phases)}), instead of {len(M)} separate searches.",
       phase="Done", title="Maximum matching: every student placed", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
