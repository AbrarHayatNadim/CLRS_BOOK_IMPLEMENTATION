"""Animation trace for the order-statistic tree, driven by the real implementation's hook.
Boxes are tree nodes: team, return and subtree size. Fill shows the red-black colour (red / dark blue = black)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x, tree_layout  # noqa: E402
from order_statistic_tree import RED, Leaderboard, load, pct  # noqa: E402

events = load(HERE.parent / "data" / "leaderboard.csv")
joins = [e for e in events if e[0] == "join"]
updates = [e for e in events if e[0] == "update"]
s = Scene("Order-statistic tree")
lb = Leaderboard()
t = lb.t
BW, BH = 124, 62


def nid(x):
    return "n" + x.key[1]


def layout():
    kids = {}

    def walk(x):
        ids = []
        for side, c in (("L", x.left), ("R", x.right)):
            if c is t.nil:
                ids.append(f"_nil_{x.key[1]}_{side}")
            else:
                ids.append(nid(c))
                walk(c)
        kids[nid(x)] = ids
    walk(t.root)
    pos = tree_layout(nid(t.root), kids, y0=160, dy=92, x_left=70, x_right=1210)
    return {k: v for k, v in pos.items() if not k.startswith("_nil")}


def draw():
    pos = layout()
    live = set()
    for x in t.inorder():
        i = nid(x)
        live.add(i)
        cx, cy = pos[i]
        st = "red" if x.color == RED else "blue"
        sub = f"{pct(-x.key[0])} · size {x.size}"
        if i in s.el:
            s.set(i, x=cx - BW / 2, y=cy - BH / 2, sub=sub, style=st)
        else:
            s.box(i, cx - BW / 2, cy - BH / 2, x.key[1], sub=sub, w=BW, h=BH, style=st)
        if x.p is not t.nil:
            s.edge("e" + i, nid(x.p), i)
        elif "e" + i in s.el:
            s.remove("e" + i)
    for e in [i for i in s.el if s.el[i]["kind"] == "box" and i.startswith("n") and i not in live]:
        s.remove(e, "e" + e)


def nth(k):
    return f"{k}{'st' if k % 10 == 1 and k != 11 else 'nd' if k % 10 == 2 and k != 12 else 'rd' if k % 10 == 3 and k != 13 else 'th'}"


def revive(*ids):
    for i in ids:
        if i in s.el:
            s.el[i].pop("_drop", None)
            s.el[i]["o"] = 1


def clear_ptrs():
    for p in [i for i in s.el if s.el[i]["kind"] == "ptr"]:
        s.remove(p)


def ptr(name, x, text, side="top", style="active"):
    s.pointer(name, nid(x), text, side=side, style=style)
    revive(name)


# ------------------------------------------------------------------ problem
s.label("ttl", 640, 200, "University trading challenge: return so far (illustrative)", size=20, anchor="middle",
        weight=700)
for k, (_, team, bp) in enumerate(joins):
    s.box("in" + team, row_x(len(joins), k, 130, 12), 270, team, sub=pct(bp), w=130, h=70)
s.label("q", 640, 410, "Questions asked after every trade: who is k-th?  what is my rank?", size=18, anchor="middle",
        style="blue", weight=600)
s.step("A live leaderboard: teams' returns change all day, and the screen keeps asking <b>who is 6th?</b> (the last finals spot) and "
       "<b>what rank is DU?</b> Re-sorting each time costs Θ(n lg n).", phase="Problem",
       title="A live trading-challenge leaderboard", dur=3.6, still=True)
s.remove("ttl", "q", *["in" + j[1] for j in joins])
s.node("lg_r", 1010, 112, "", r=9, style="red")
s.label("lg_rt", 1026, 117, "red node", size=14, style="red", weight=700)
s.node("lg_b", 1115, 112, "", r=9, style="blue")
s.label("lg_bt", 1131, 117, "black node", size=14, style="blue", weight=700)

mode = {"m": "build", "path": []}


def hook(event, info):
    m = mode["m"]
    if event == "insert" and m in ("build", "update"):
        z = info["z"]
        draw()
        clear_ptrs()
        ptr("pz", z, "new")
        n = t.root.size
        if m == "build":
            cap = (f"<b>{z.key[1]}</b> joins at {pct(-z.key[0])}. Every node on its search path gains one in "
                   f"<i>size</i>; the root now counts {n} teams.") if z.p is not t.nil else \
                  f"<b>{z.key[1]}</b> joins first: a one-node tree of size 1."
            s.step(cap, phase="Insert", title="RB-INSERT, adding 1 to size on the way down",
                   dur=1.9 if n <= 3 else 1.5)
        else:
            s.step(f"Re-insert <b>{z.key[1]}</b> at {pct(-z.key[0])}: it lands at the far left (best) and sizes "
                   f"on its path grow by one.", dur=2.4)
    elif event == "rotate" and m in ("build", "update"):
        x, y = info["x"], info["y"]
        draw()
        clear_ptrs()
        ptr("py", y, "y", style="blue")
        ptr("px", x, "x", side="bottom", style="blue")
        s.step(f"A rotation rebalances (red-black fixup). Only two sizes change: {y.key[1]} takes {x.key[1]}'s old "
               f"size <b>{y.size}</b>, and {x.key[1]} recomputes left + right + 1 = <b>{x.size}</b>. O(1) work.",
               phase="Rotate", dur=2.8, still=(t.rotations == 1))
    elif event == "select" and m == "select":
        x, i, r = info["x"], info["i"], info["r"]
        clear_ptrs()
        ptr("ps", x, f"i = {i}")
        if i == r:
            s.set(nid(x), style="done")
            s.step(f"At {x.key[1]}: r = left size + 1 = <b>{r}</b> = i. Found: <b>{x.key[1]}</b> is 6th, the last team into the finals.",
                   dur=2.6, still=True)
        elif i < r:
            s.step(f"At {x.key[1]}: r = left size + 1 = <b>{r}</b>. Since i = {i} &lt; r, the answer is in the "
                   f"<i>left</i> subtree, still as the {nth(i)} there.", dur=2.6)
        else:
            s.step(f"At {x.key[1]}: r = left size + 1 = <b>{r}</b>. Since i = {i} &gt; r, skip {r} teams and look "
                   f"for the {nth(i - r)} in the <i>right</i> subtree.", dur=2.6)
    elif event == "rank" and m == "rank":
        y, r, add = info["y"], info["r"], info["add"]
        clear_ptrs()
        ptr("pr", y, f"r = {r}")
        if add is None:
            s.step(f"Start at {y.key[1]}: r = its left size + 1 = <b>{r}</b> (its place inside its own subtree).",
                   dur=2.4)
        elif add:
            s.step(f"Climb to {y.key[1]}: we came from its <i>right</i>, so {y.key[1]} plus its left subtree "
                   f"rank ahead: {add} more teams, r = <b>{r}</b>.", dur=2.6)
        else:
            s.step(f"Climb to {y.key[1]}: we came from its <i>left</i>, so nobody new ranks ahead: r stays "
                   f"<b>{r}</b>.", dur=2.4)
    elif event == "delete" and m == "update":
        draw()
        clear_ptrs()
        s.step(f"An update is delete + insert. Deleting <b>{info['z'].key[1]}</b>'s old entry lowers the size of "
               f"every node on the path up to the root by one.", phase="Update",
               title="Score update: RB-DELETE then RB-INSERT", dur=2.6)


lb.t.on_step = hook
for _, team, bp in joins:
    lb.post(team, bp)
clear_ptrs()
s.count(teams=t.root.size, height=t.height(), rotations=t.rotations)
s.step(f"All {t.root.size} teams are in. Each node's <b>size</b> = left size + right size + 1. "
       f"Height {t.height()}, so every query below touches at most {t.height() + 1} nodes.", phase="Built",
       title="Leaderboard as an order-statistic tree", dur=2.6)

mode["m"] = "select"
s.step("The top 6 reach the finals. Who is <b>6th</b>? OS-SELECT(root, 6) uses sizes to skip whole subtrees instead of listing everybody.",
       phase="OS-SELECT", title="OS-SELECT(root, 6): who is 6th?", dur=2.4)
lb.kth(6)
clear_ptrs()
draw()

mode["m"] = "rank"
du = t.search((-lb.score["DU"], "DU"))
s.set(nid(du), style="chosen")
s.step("What is <b>DU</b>'s rank? OS-RANK climbs from DU to the root, adding the teams that come before it.",
       phase="OS-RANK", title="OS-RANK(DU): climb to the root", dur=2.4)
r_du = t.os_rank(du)
clear_ptrs()
ptr("pdu", du, f"rank {r_du}", style="done")
s.set(nid(du), style="done")
s.step(f"At the root: <b>DU is {r_du}th</b> of {t.root.size}. Select and rank each cost O(lg n): one path, "
       f"no sorting.", dur=2.4, still=True)
clear_ptrs()
draw()

mode["m"] = "update"
for _, team, bp in updates:
    lb.post(team, bp)
clear_ptrs()
draw()
mode["m"] = "quiet"
r_ukm, r_du2, third = lb.rank(updates[0][1]), lb.rank("DU"), lb.kth(6)[0]
top3 = [lb.kth(k)[0] for k in (1, 2, 3)]
for k, tm in enumerate(top3):
    ptr(f"top{k}", t.search((-lb.score[tm], tm)), f"#{k + 1}", style="done")
ptr("pdu2", t.search((-lb.score["DU"], "DU")), f"#{r_du2}", style="blue")
s.count(teams=t.root.size, height=t.height(), rotations=t.rotations)
s.step(f"{updates[0][1]} jumps to <b>#{r_ukm}</b>; DU slips to <b>#{r_du2}</b>, so OS-SELECT(root, 6) now returns <b>{third}</b>. "
       f"Top 3: {', '.join(top3)}. Every update and query stayed O(lg n).", phase="Done",
       title="Leaderboard after the update", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
