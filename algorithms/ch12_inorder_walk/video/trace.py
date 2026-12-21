"""Animation trace for the inorder tree walk, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x, tree_layout  # noqa: E402
from inorder_walk import build, inorder_tree_walk, load, postorder, preorder  # noqa: E402

rows = load(HERE.parent / "data" / "accounts.csv")
root = build(rows)
n = len(rows)
s = Scene("Inorder tree walk")


def nid(x):
    return f"a{x.key}"


# layout with a phantom slot for each missing child so left/right stay visible
kids, k = {}, [0]


def walk(x):
    ids = []
    for c in (x.left, x.right):
        if c is None:
            k[0] += 1
            ids.append(f"_nil{k[0]}")
        else:
            ids.append(nid(c))
            walk(c)
    kids[nid(x)] = ids


walk(root)
pos = tree_layout(nid(root), kids, y0=162, dy=84, x_left=40, x_right=820)
nodes = preorder(root, [])
for x in nodes:
    px, py = pos[nid(x)]
    s.node(nid(x), px, py, str(x.key), r=31)
for x in nodes:
    if x.p is not None:
        s.edge("e" + nid(x), nid(x.p), nid(x))
s.label("idx", 430, 112, "BST index of a branch's accounts (keyed by account number)", size=15, anchor="middle",
        style="muted")
s.step("A branch keeps its accounts in a BST keyed by account number. At close of day the auditor wants a report "
       "<b>sorted by account number</b>.", phase="Problem", title="End-of-day report from a BST index", dur=3.4, still=True)

s.rect("stackbg", 880, 110, 340, 300, style="blue", label="call stack (recursion)")
s.rect("outbg", 60, 452, 1160, 104, style="muted", label="report, in printed order")
s.step("INORDER-TREE-WALK(x): walk x's <i>left</i> subtree, <b>print x</b>, then walk its <i>right</i> subtree. "
       "The call stack on the right shows the pending calls.", phase="Plan", title="Left, print, right", dur=3.0)

frames = []           # stack of node ids
printed = []
OW = 120
state = {"visits": 0, "total": 0}


def frame_y(d):
    return 350 - d * 56


def hook(event, x, depth):
    i = nid(x)
    fid = "f" + i
    detailed = state["visits"] < 4
    if event == "enter":
        frames.append(i)
        s.box(fid, 900, frame_y(depth), f"WALK({x.key})", sub="walk left first", w=300, h=48, style="active")
        s.set(i, style="active")
        if detailed:
            s.count(printed=state["visits"], total_RM=state["total"])
            left = "its left subtree" if x.left else "an empty left subtree"
            s.step(f"Call WALK({x.key}). Everything smaller sits in {left}, so that must be printed first.",
                   phase="Walk", title="Descend left before printing", dur=1.9)
    elif event == "visit":
        state["visits"] += 1
        state["total"] += x.balance
        s.set(fid, sub="print, then walk right", style="chosen")
        s.set(i, style="chosen")
        k = len(printed)
        printed.append(i)
        s.box("o" + i, row_x(n, k, OW, 12), 478, str(x.key), sub=f"RM{x.balance}", w=OW, h=64, style="chosen")
        s.count(printed=state["visits"], total_RM=state["total"])
        why = ("Its left subtree is done" if x.left else "It has no left subtree")
        s.step(f"{why}, so print <b>{x.key}</b> (RM{x.balance}). It is line {k + 1} of the report.",
               phase="Print", title="Print in the middle: left, node, right", dur=2.1 if detailed else 1.9,
               still=state["visits"] in (1, 5))
        s.set("o" + i, style="done")
        s.set(i, style="done")
    elif event == "leave":
        frames.pop()
        s.remove(fid)
        if detailed:
            s.step(f"WALK({x.key}) returns: its whole subtree is printed. Control goes back to the caller.",
                   phase="Return", dur=1.7)


inorder_tree_walk(root, lambda x: None, on_step=hook)
s.count(printed=state["visits"], total_RM=state["total"])
s.step(f"The stack is empty: all <b>{n}</b> accounts printed in ascending order, each node entered exactly once. "
       f"That is Θ(n) time.", phase="Result", title="Sorted report in Θ(n)", dur=2.8)

pre = " ".join(str(x.key) for x in preorder(root, []))
post = " ".join(str(x.key) for x in postorder(root, []))
s.label("pre", 900, 150, "Preorder (root first):", size=15, weight=700, style="blue")
s.label("pre2", 900, 175, pre, size=15)
s.label("post", 900, 225, "Postorder (root last):", size=15, weight=700, style="blue")
s.label("post2", 900, 250, post, size=15)
s.label("why1", 900, 300, "Preorder: re-inserting rebuilds", size=14, style="muted")
s.label("why2", 900, 320, "the same tree (index backup).", size=14, style="muted")
s.label("why3", 900, 350, "Postorder: children before parent,", size=14, style="muted")
s.label("why4", 900, 370, "e.g. subtree balance totals.", size=14, style="muted")
s.set("stackbg", label="other walk orders")
s.step(f"Report total <b>RM{state['total']}</b> over {n} accounts. Only the <i>inorder</i> walk gives sorted output; "
       f"the other two orders serve other jobs.", phase="Done", title="Report printed in account order", dur=4.0,
       still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
