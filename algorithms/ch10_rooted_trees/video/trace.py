"""Animation trace for left-child right-sibling trees, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, tree_layout  # noqa: E402
from rooted_trees import load  # noqa: E402

t = load(HERE.parent / "data" / "org_chart.csv")
BW, BH = 118, 58
s = Scene("Rooted trees: left-child, right-sibling")
edges = set()


def positions():
    kids = {k: [c.key for c in t.children(x)] for k, x in t.nodes.items()}
    return tree_layout(t.root.key, kids, y0=160, dy=118, x_left=60, x_right=1220)


def place():
    for k, (cx, cy) in positions().items():
        s.set(k, x=cx - BW / 2, y=cy - BH / 2)


def draw(lcrs=True):
    """(Re)draw pointers: p as grey lines, left_child blue, right_sibling green."""
    new = {}
    for k, x in t.nodes.items():
        if x.p is not None:
            new[f"p_{k}"] = (x.p.key, k, "muted" if lcrs else "default", False)
        if lcrs and x.left_child is not None:
            new[f"lc_{k}"] = (k, x.left_child.key, "blue", True)
        if lcrs and x.right_sibling is not None:
            new[f"rs_{k}"] = (k, x.right_sibling.key, "done", True)
    for e in edges - set(new):
        s.remove(e)
    for e, (a, b, st, d) in new.items():
        if e in edges:
            s.set(e, a=a, b=b, style=st)
        else:
            s.edge(e, a, b, directed=d, style=st)
    edges.clear(); edges.update(new)


pos = positions()
for k, x in t.nodes.items():
    cx, cy = pos[k]
    s.box(k, cx - BW / 2, cy - BH / 2, k, sub=x.title, w=BW, h=BH)
draw(lcrs=False)
s.count(visited=0)
s.step("A fintech's org chart: 12 roles, and each manager has a <b>different number</b> of direct reports. "
       "How do we store a tree when the branching is not fixed?", phase="Problem", title="Store an org chart", dur=3.6,
       still=True)
draw(lcrs=True)
s.label("leg", 40, 104, "blue: left_child  ·  green: right_sibling  ·  grey: p (manager)", size=14, weight=700)
s.step("Left-child, right-sibling: every node keeps just <b>three pointers</b>: its manager <i>p</i>, its first report "
       "<i>left_child</i>, and its next colleague <i>right_sibling</i>. O(n) space for any shape.",
       phase="Plan", title="Three pointers per node", dur=3.8)

state = {"visited": 0, "mode": None, "chain": []}


def hook(ev, x, info):
    if state["mode"] == "count" and ev == "visit":
        via, frm = info
        state["visited"] += 1
        e = f"lc_{frm.key}" if via == "child" else f"rs_{frm.key}"
        s.set(e, style="active")
        s.set(x.key, style="chosen")
        s.count(visited=state["visited"])
        how = (f"go <b>down</b> {frm.key}.left_child" if via == "child" else f"go <b>across</b> {frm.key}.right_sibling")
        s.step(f"From {frm.key}, {how} to <b>{x.key}</b> ({x.title}). Reports counted so far: {state['visited']}.",
               phase="Headcount", title="Walk the CTO's subtree", dur=2.6, still=(state["visited"] == 3))
        s.set(x.key, style="blue")
    elif state["mode"] == "chain" and ev == "up":
        state["chain"].append(x.key)
    elif state["mode"] == "move":
        if ev == "scan":
            s.set(x.key, style="active")
            s.set(f"rs_{x.key}", style="active")
            s.step(f"To unlink TRS, walk {info.key}'s child chain to TRS's left sibling: <b>{x.key}</b>. "
                   f"Set {x.key}.right_sibling = TRS.right_sibling (none).", phase="Reorg", title="Move Treasury to Operations",
                   dur=3.2)
            s.set(x.key, style="default")
        elif ev == "unlink":
            draw()
            s.set(x.key, x=1100, y=150, style="red")
            s.step("TRS is detached with its whole (empty) team: its p and right_sibling are cleared. "
                   "CFO now has one direct report.", dur=2.8)
        elif ev == "link":
            draw()
            place()
            s.set(x.key, style="chosen")
            s.set(f"lc_{info.key}", style="active"); s.set(f"rs_{x.key}", style="active")
            s.step(f"ADD as first child in O(1): TRS.right_sibling = {info.key}'s old left_child (OPS), then "
                   f"{info.key}.left_child = TRS. Three pointer writes.", dur=3.2)
            s.set(f"lc_{info.key}", style="blue"); s.set(f"rs_{x.key}", style="done")
            s.set(x.key, style="default")


t.on_step = hook
# 1) headcount under the CTO
state["mode"] = "count"
s.set("CTO", style="active")
s.step("HR asks: <b>how many people report to the CTO</b>, directly or not? Start at CTO and follow pointers through its subtree.",
       phase="Headcount", title="Walk the CTO's subtree", dur=3.0)
s.set("CTO", style="default")
n_cto = t.headcount("CTO")
s.step(f"The walk ends when there is no child or sibling left to follow: <b>{n_cto} people</b> report to the CTO. "
       f"Each pointer was followed once: time proportional to the team size.", dur=3.2)
for k in t.nodes:
    s.set(k, style="default")
for e in list(edges):
    if e.startswith("lc_"):
        s.set(e, style="blue")
    elif e.startswith("rs_"):
        s.set(e, style="done")

# 2) reporting chain via p pointers
state["mode"] = "chain"
chain = t.chain_to_root("FE")
for a, b in zip(chain, chain[1:]):
    s.set(f"p_{a}", style="red")
for k in chain:
    s.set(k, style="red" if k == "FE" else "blue")
s.step(f"Approval chain for a frontend engineer: follow <i>p</i> upward, <b>{' &gt; '.join(chain)}</b>. "
       f"Depth {len(chain) - 1}, one pointer per level.", phase="Chain", title="Who approves FE's expense claim?", dur=3.4)
for a, b in zip(chain, chain[1:]):
    s.set(f"p_{a}", style="muted")
for k in chain:
    s.set(k, style="default")

# 3) reorganisation
state["mode"] = "move"
t.move("TRS", "COO")
state["mode"] = None
heads = {h.key: t.headcount(h.key) for h in t.children(t.root)}
for k in heads:
    s.set(k, style="done", sub=f"{heads[k]} reports")
s.count(visited=state["visited"])
s.step(f"After the reorg: CFO <b>{heads['CFO']}</b>, CTO <b>{heads['CTO']}</b>, COO <b>{heads['COO']}</b> reports. "
       f"No arrays were resized: three pointers per person, whatever the shape of the company.",
       phase="Done", title="Org chart after the reorg", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
