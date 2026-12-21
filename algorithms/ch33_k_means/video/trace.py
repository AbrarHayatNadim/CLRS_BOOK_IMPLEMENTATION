"""Animation trace for k-means (Lloyd's procedure), driven by the real implementation's hook.
Left: customers on a spending scatter (nodes), cluster centers as larger nodes, spokes = assignments.
Right: the three centers and the objective after each assignment step."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from k_means import k_means, load  # noqa: E402

names, pts = load(HERE.parent / "data" / "customers.csv")
K = 3
events = []
res = k_means(pts, K, on_step=lambda ev, info: events.append((ev, info)))

PX0, PX1, XMAX = 110, 690, 5.5
PY0, PY1, YMAX = 510, 115, 5.0
STY = ["blue", "chosen", "done"]
SEG = ["Low activity", "Travellers", "Everyday spenders"]


def px(x):
    return PX0 + (PX1 - PX0) * x / XMAX


def py(y):
    return PY0 - (PY0 - PY1) * y / YMAX


s = Scene("k-means clustering")
s.label("o", px(0), py(0), "")
s.label("xe", px(XMAX), py(0), "")
s.label("ye", px(0), py(YMAX), "")
s.edge("ax", "o", "xe", style="muted", width=2)
s.edge("ay", "o", "ye", style="muted", width=2)
for v in range(0, 6):
    s.label(f"xt{v}", px(v), py(0) + 22, str(v), size=12, anchor="middle", style="muted")
for v in range(1, 6):
    s.label(f"yt{v}", px(0) - 10, py(v) + 4, str(v), size=12, anchor="end", style="muted")
s.label("xl", px(XMAX), py(0) + 44, "groceries & bills (RM k / month)", size=13, anchor="end", style="muted")
s.label("yl", px(0) - 40, py(YMAX) - 14, "travel & dining (RM k / month)", size=13, style="muted")
for i, (x, y) in enumerate(pts):
    s.node(f"p{i}", px(x), py(y), names[i], r=16)
for c in range(K):                       # centers drawn after (on top of) the customers
    s.node(f"m{c}", px(pts[c][0]), py(pts[c][1]), f"μ{c + 1}", r=18, style="active")
    s.hide(f"m{c}")
s.count(iteration=0, objective="–")
s.step("A bank wants <b>3 customer segments</b> for card offers. Each of 12 customers is a point: monthly spend on "
       "groceries & bills (across) and on travel & dining (up).",
       phase="Problem", title="Segment card customers by spending", dur=4.4, still=True)

RX = 780
s.label("rt", RX, 128, "cluster centers μ", size=16, weight=700)
for c in range(K):
    s.box(f"cb{c}", RX, 145 + c * 72, "", sub="", w=210, h=60, style=STY[c])
    s.hide(f"cb{c}")
s.label("ht", RX, 385, "objective f = Σ squared distance to own center", size=14, weight=700)
hist_ids = []


def center_box(c, cen, assign):
    size = sum(1 for a in assign if a == c)
    s.set(f"cb{c}", text=f"μ{c + 1} = ({cen[0]:.3f}, {cen[1]:.3f})",
          sub=f"{size} customer{'s' if size != 1 else ''}" if size else "starts at " + names[c])
    s.show(f"cb{c}")


def place_centers(cen):
    for c in range(K):
        s.set(f"m{c}", x=px(cen[c][0]), y=py(cen[c][1]))


for ev, info in events:
    cen, asg = info["centers"], info["assign"]
    if ev == "init":
        for c in range(K):
            s.show(f"m{c}")
            center_box(c, cen[c], asg)
            s.set(f"p{c}", style=STY[c])
        s.step("Lloyd's procedure needs starting centers. To make runs reproducible we take the <b>first 3 customers</b> "
               "in the file (C01, C02, C03). Two of them are both low spenders: a poor start on purpose.",
               phase="Initialise", title="Start: k = 3 centers", dur=4.4)
        q = names.index("C04")
        for c in range(K):
            d2 = (pts[q][0] - cen[c][0]) ** 2 + (pts[q][1] - cen[c][1]) ** 2
            s.edge(f"dq{c}", f"p{q}", f"m{c}", label=f"{d2:.2f}", style="active" if c == 1 else "muted", width=2)
        s.set(f"p{q}", style="active")
        s.step("How a customer picks a center: C04 compares <b>squared distances</b> to μ1, μ2 and μ3 "
               "(labels on the lines) and joins the smallest, μ2. Ties would go to the lower number.",
               phase="Initialise", title="Nearest center = smallest squared distance", dur=4.0)
        s.remove("dq0", "dq1", "dq2")
    elif ev == "assign":
        it, f, ch = info["it"], info["f"], info["changed"]
        for i, a in enumerate(asg):
            s.set(f"p{i}", style=STY[a])
            if f"sp{i}" in s.el:
                s.set(f"sp{i}", b=f"m{a}", style=STY[a])
            else:
                s.edge(f"sp{i}", f"p{i}", f"m{a}", style=STY[a], width=1.5)
        for c in range(K):
            center_box(c, cen[c], asg)
            s.set(f"m{c}", style="active")
        s.box(f"h{it}", RX + (it - 1) * 112, 400, f"{f:.2f}", sub=f"after round {it}", w=100, h=54,
              style="chosen" if ch else "done")
        for j in range(1, it):
            s.set(f"h{j}", style="default")
        s.count(iteration=it, objective=f"{f:.2f}")
        if it == 1:
            msg = (f"<b>Assign</b>: every customer joins its nearest center. μ1 keeps only C01; μ2 and μ3 each grab some "
                   f"low spenders or everyday spenders <i>plus</i> some travellers: f = <b>{f:.2f}</b>.")
        elif ch:
            msg = f"Round {it} assign: <b>{ch} customer{'s' if ch != 1 else ''}</b> switch to a closer center; f drops to <b>{f:.2f}</b>."
        else:
            msg = f"Round {it} assign: <b>nobody switches</b>, so the centers will not move again. Lloyd's procedure stops."
        s.step(msg, phase=f"Round {it}: assign", title="Assign each customer to the nearest center",
               dur=4.2 if it == 1 else 4.0, still=(it == 2))
    elif ev == "update":
        it = info["it"]
        place_centers(cen)
        for c in range(K):
            center_box(c, cen[c], asg)
            s.set(f"m{c}", style=STY[c])
        moved = {1: "μ2 is pulled up towards the travellers it holds; μ1 stays on C01.",
                 2: "μ2 lands among the travellers; μ1 and μ3 settle in their own groups."}.get(it, "")
        s.step(f"<b>Update</b>: move each center to the <i>mean</i> of its customers. {moved} "
               f"This can only lower f (now {info['f']:.2f}).",
               phase=f"Round {it}: update", title="Move each center to its cluster's mean", dur=3.8)

for i, a in enumerate(res.assign):
    s.set(f"p{i}", style=STY[a])
s.step("A <b>fixed point</b>: every customer is nearest its own center and every center is the mean of its customers. "
       "That is a local optimum of f; a different start could give a different (possibly worse) answer.",
       phase="Converged", title="Why Lloyd's procedure stops", dur=4.2)
SEG_XY = [(1.75, 1.2), (2.85, 4.75), (3.4, 2.35)]
for c in range(K):
    s.set(f"m{c}", style=STY[c])
    s.label(f"seg{c}", px(SEG_XY[c][0]), py(SEG_XY[c][1]), SEG[c], size=15, weight=800,
            style=STY[c] if STY[c] != "chosen" else "active")
    s.set(f"cb{c}", text=f"{SEG[c]}", sub=f"μ{c + 1} = ({res.centers[c][0]:.3f}, {res.centers[c][1]:.3f}) · "
          f"{sum(1 for a in res.assign if a == c)} customers")
s.count(iteration=res.iterations, objective=f"{res.objective:.2f}")
s.step(f"Converged after <b>{res.iterations} rounds</b>: low-activity, traveller and everyday-spender segments of 4 "
       f"customers each, f = <b>{res.objective:.2f}</b> (from {res.history[0]:.2f}). Each round costs Θ(nkd).",
       phase="Done", title="Three customer segments", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
