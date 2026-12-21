"""Animation trace for the Hungarian algorithm, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from hungarian import hungarian, load  # noqa: E402

A, SITES, C = load(HERE.parent / "data" / "travel_cost.csv")
n = len(A)
ROWS = [182, 267, 352, 437, 522]
GLX, GRX, GW, GH = 40, 300, 120, 50                  # equality-subgraph columns
HX, HW, CX0, CW, GAP, CH = 560, 110, 682, 100, 8, 64  # matrix: row headers, cells


def cx(r):
    return CX0 + r * (CW + GAP)


s = Scene("Hungarian algorithm")
s.label("gl", GLX + GW / 2, 132, "Auditors", size=15, weight=700, anchor="middle")
s.label("gr", GRX + GW / 2, 132, "Client sites", size=15, weight=700, anchor="middle")
for i in range(n):
    s.box("a" + A[i], GLX, ROWS[i] - GH / 2, A[i], w=GW, h=GH)
    s.box("s" + SITES[i], GRX, ROWS[i] - GH / 2, SITES[i], w=GW, h=GH)
    s.box("rh" + A[i], HX, ROWS[i] - CH / 2, A[i], w=HW, h=CH)
    s.box("ch" + SITES[i], cx(i), 86, SITES[i], w=CW, h=58)
for l in range(n):
    for r in range(n):
        s.box(f"c{l}_{r}", cx(r), ROWS[l] - CH / 2, f"{C[l][r]}", w=CW, h=CH)
        s.edge(f"g{l}_{r}", "a" + A[l], "s" + SITES[r])
        s.hide(f"g{l}_{r}")
s.count(matched=0, relabels=0)
s.step("Five auditors must each visit one client site this week. The table shows each auditor's travel cost (RM). "
       "Assign one auditor per site so that the <b>total travel cost is as small as possible</b>.",
       phase="Problem", title="Assign auditors to client sites", dur=4.4, still=True)

st = {"rel": 0, "aug": 0, "prev_tight": set()}


def slack(state, l, r):
    return C[l][r] - state["yl"][l] - state["yr"][r]


def render(state, FL=(), FR=(), path=(), only_matched=False):
    ml = state["mate_l"]
    tight = set()
    for l in range(n):
        s.set("rh" + A[l], sub=f"y = {state['yl'][l]}", style="active" if l in FL else "default")
        s.set("a" + A[l], style="active" if l in FL else "done" if ml[l] != -1 else "default")
    for r in range(n):
        s.set("ch" + SITES[r], sub=f"y = {state['yr'][r]}", style="active" if r in FR else "default")
        s.set("s" + SITES[r], style="active" if r in FR else "done" if r in ml else "default")
    for l in range(n):
        for r in range(n):
            sl = slack(state, l, r)
            on_path = (l, r) in path
            sty = "chosen" if on_path else "done" if ml[l] == r else "blue" if sl == 0 else "default"
            s.set(f"c{l}_{r}", text=str(sl), sub=f"cost {C[l][r]}", style=sty)
            if sl == 0:
                tight.add((l, r))
            if sl == 0 and not (only_matched and ml[l] != r):
                s.show(f"g{l}_{r}")
                s.set(f"g{l}_{r}", style="active" if on_path else "done" if ml[l] == r else "blue")
            else:
                s.hide(f"g{l}_{r}")
    s.count(matched=sum(1 for x in ml if x != -1), relabels=st["rel"])
    return tight


def hook(event, info, state):
    if event == "init":
        st["prev_tight"] = render(state)
        s.step("Give each auditor a label y = their cheapest trip, each site y = 0, so y(auditor) + y(site) ≤ cost "
               "everywhere. Cells now show the <b>slack</b> cost − y − y; blue zeros are <i>tight</i> pairs.",
               phase="Labels", title="Feasible labels and the equality subgraph", dur=4.4)
    elif event == "greedy":
        st["prev_tight"] = render(state)
        free = [A[l] for l in range(n) if state["mate_l"][l] == -1]
        s.step(f"Greedily match along tight pairs: 3 auditors placed (green). <b>{' and '.join(free)}</b> are left: "
               f"their only zero-slack sites are already taken.", phase="Greedy", title="Start with a greedy matching",
               dur=4.0)
    elif event == "relabel":
        delta, FL, FR = info
        st["rel"] += 1
        tight = render(state, FL, FR)
        new = sorted(tight - st["prev_tight"])
        st["prev_tight"] = tight
        newtxt = ", ".join(f"{A[l]}–{SITES[r]}" for l, r in new)
        msg = (f"The search from the free auditors (orange rows, reaching orange sites) is stuck. Smallest slack to an "
               f"unreached site: <b>δ = {delta}</b>. Add δ to orange rows, subtract it from orange columns: "
               f"new tight pair {newtxt}.")
        s.step(msg, phase=f"Relabel {st['rel']}", title="No tight path: adjust the labels", dur=4.6,
               still=(st["rel"] == 1))
    else:
        st["aug"] += 1
        path = info
        tight = render(state, path=path, only_matched=True)
        st["prev_tight"] = tight
        pairs = ", ".join(f"{A[l]}→{SITES[r]}" for l, r in path)
        if len(path) == 1:
            msg = f"A tight edge now reaches a free site: <b>{pairs}</b>. Augment: one more auditor placed."
        else:
            old = ", ".join(f"{A[path[i + 1][0]]}→{SITES[path[i][1]]}" for i in range(len(path) - 1))
            msg = (f"Augmenting path through tight pairs: the new assignments <b>{pairs}</b> (orange) replace "
                   f"{old}. M ⊕ P places one more auditor: now all {n}.")
        s.step(msg, phase=f"Augment {st['aug']}", title="Augment along tight edges", dur=4.4,
               still=(st["aug"] == 2))


mate, total, yl, yr, rel = hungarian(C, on_step=hook)
for l in range(n):
    for r in range(n):
        s.set(f"c{l}_{r}", style="done" if mate[l] == r else "muted")
        if mate[l] != r:
            s.hide(f"g{l}_{r}")
        else:
            s.set(f"g{l}_{r}", style="done")
for i in range(n):
    s.set("rh" + A[i], style="default")
    s.set("ch" + SITES[i], style="default")
    s.set("a" + A[i], style="done")
    s.set("s" + SITES[i], style="done")
s.step(f"Optimal: <b>RM {total}</b> ({' + '.join(str(C[l][mate[l]]) for l in range(n))}). Proof: labels sum to "
       f"{sum(yl) + sum(yr)} and every assignment costs at least the label sum, because y(l) + y(r) ≤ cost on every pair.",
       phase="Done", title="Minimum total travel cost: RM 390", dur=4.8, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
