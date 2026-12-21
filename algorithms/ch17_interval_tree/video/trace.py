"""Animation trace for the interval tree, driven by the real implementation's hook.
Boxes are tree nodes: the meeting's interval and the subtree max. Fill shows the red-black colour."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, tree_layout  # noqa: E402
from interval_tree import (FIRE_DRILL, FREE_SLOT, MAINTENANCE, RED, IntervalTree, hhmm, load, run,  # noqa: E402
                           span)

bookings = load(HERE.parent / "data" / "bookings.csv")
expected = run(bookings)[1]                      # the implementation's printed answer
s = Scene("Interval tree")
t = IntervalTree()
BW, BH = 128, 62
ids = {b: f"n{k}" for k, b in enumerate(bookings)}


def nid(x):
    return ids[x.int]


def layout():
    kids = {}

    def walk(x):
        out = []
        for side, c in (("L", x.left), ("R", x.right)):
            if c is t.nil:
                out.append(f"_nil_{nid(x)}_{side}")
            else:
                out.append(nid(c))
                walk(c)
        kids[nid(x)] = out
    walk(t.root)
    pos = tree_layout(nid(t.root), kids, y0=185, dy=100, x_left=60, x_right=1220)
    return {k: v for k, v in pos.items() if not k.startswith("_nil")}


def draw(keep_style=False):
    pos = layout()
    live = set()
    for x in t.inorder():
        i = nid(x)
        live.add(i)
        cx, cy = pos[i]
        st = "red" if x.color == RED else "blue"
        sub = f"max {hhmm(x.max)}"
        if i in s.el:
            s.set(i, x=cx - BW / 2, y=cy - BH / 2, sub=sub)
            if not keep_style:
                s.set(i, style=st)
        else:
            s.box(i, cx - BW / 2, cy - BH / 2, span(x.int), sub=sub, w=BW, h=BH, style=st)
        if x.p is not t.nil:
            s.edge("e" + i, nid(x.p), i)
        elif "e" + i in s.el:
            s.remove("e" + i)
    for e in [i for i in s.el if s.el[i]["kind"] == "box" and i.startswith("n") and i not in live]:
        s.remove(e, "e" + e)


def revive(*names):
    for i in names:
        if i in s.el:
            s.el[i].pop("_drop", None)
            s.el[i]["o"] = 1


def clear_ptrs():
    for p in [i for i in s.el if s.el[i]["kind"] == "ptr"]:
        s.remove(p)


def ptr(name, x, text, side="top", style="active"):
    s.pointer(name, nid(x), text, side=side, style=style)
    revive(name)


# ------------------------------------------------------------------ problem: the day's timeline
X0, X1, T0, T1 = 60, 1220, 8 * 60, 17 * 60 + 30


def tx(m):
    return X0 + (m - T0) * (X1 - X0) / (T1 - T0)


lanes = []                                       # greedy lane assignment so bars do not overlap on screen
for b in sorted(bookings, key=lambda b: b.low):
    for k, end in enumerate(lanes):
        if end < b.low:
            lanes[k] = b.high
            lane = k
            break
    else:
        lanes.append(b.high)
        lane = len(lanes) - 1
    s.box("tl" + ids[b], tx(b.low), 215 + lane * 82, b.name, sub=span(b), w=tx(b.high) - tx(b.low), h=64)
for h in range(8, 18):
    s.label(f"hr{h}", tx(h * 60), 455, f"{h:02d}:00", size=13, anchor="middle", style="muted")
s.rect("axis", X0, 435, X1 - X0, 2, style="muted")
s.label("tlt", 640, 135, "Today's bookings across the floor's meeting rooms (illustrative)", size=19, anchor="middle",
        weight=700)
s.step("An office floor has 8 meetings booked today. Before any slot is used, the system must answer: "
       "<b>does anything overlap this time?</b>", phase="Problem", title="Which meetings clash with a time slot?",
       dur=3.6, still=True)
s.rect("q1", tx(MAINTENANCE.low), 200, tx(MAINTENANCE.high) - tx(MAINTENANCE.low), 230, style="red",
       label="")
s.label("q1t", (tx(MAINTENANCE.low) + tx(MAINTENANCE.high)) / 2, 190, f"{MAINTENANCE.name} {span(MAINTENANCE)}", size=15, style="red",
        weight=700, anchor="middle")
s.step(f"First question: IT wants a network maintenance window <b>{span(MAINTENANCE)}</b>. Which meeting would "
       f"it hit? Scanning all n bookings is Θ(n).", dur=3.0)
s.remove("tlt", "axis", "q1", "q1t", *[f"hr{h}" for h in range(8, 18)], *["tl" + ids[b] for b in bookings])

# ------------------------------------------------------------------ build
for b in bookings:
    t.insert(b)
draw()
s.node("lg_r", 1010, 112, "", r=9, style="red")
s.label("lg_rt", 1026, 117, "red node", size=14, style="red", weight=700)
s.node("lg_b", 1115, 112, "", r=9, style="blue")
s.label("lg_bt", 1131, 117, "black node", size=14, style="blue", weight=700)
s.count(meetings=len(bookings), height=t.height())
s.step("INTERVAL-INSERT puts each booking in a red-black tree keyed by its <b>start time</b>, so the in-order walk "
       "lists meetings by start.", phase="Build", title="A red-black tree keyed on start time", dur=3.0)
ptr("pm", t.root, f"max {hhmm(t.root.max)}", style="blue")
s.step(f"The extra field: <b>x.max</b> = the latest end time anywhere in x's subtree. The root's max "
       f"{hhmm(t.root.max)} is the end of the day's last meeting.", dur=3.0, still=True)
clear_ptrs()

# ------------------------------------------------------------------ searches
state = {"q": None}


def hook(event, info):
    q = state["q"]
    if event == "search":
        x, left = info["x"], info["left"]
        s.set(nid(x), style="muted")
        clear_ptrs()
        ptr("px", x, "x")
        s.count(visited=t.visited)
        if left:
            why = (f"no clash with {x.int.name}. Its left subtree's max {hhmm(x.left.max)} ≥ {hhmm(q.low)}, so "
                   f"if any clash exists, one is on the <b>left</b>.")
        elif x.left is t.nil:
            why = f"no clash with {x.int.name}, and there is no left subtree: go <b>right</b>."
        else:
            why = (f"no clash with {x.int.name}. Everything on the left ends by {hhmm(x.left.max)}, before "
                   f"{hhmm(q.low)}: skip it and go <b>right</b>.")
        s.step(f"At {span(x.int)}: {why}", dur=2.6)
    elif event == "found":
        x = info["x"]
        clear_ptrs()
        ptr("px", x, "clash!", style="red")
        s.set(nid(x), style="active")
        s.count(visited=t.visited)
        s.step(f"<b>{x.int.name} {span(x.int)}</b> overlaps {span(q)}: found after {t.visited} nodes. IT must "
               f"move the window or the meeting.", dur=3.0, still=True)
    elif event == "none":
        clear_ptrs()
        s.count(visited=t.visited)
        s.step(f"We fell off the tree at a nil child after {t.visited} nodes: <b>{span(q)} is free</b>. "
               f"The max test guarantees the skipped subtrees hold no clash.", dur=3.0)
    elif event == "delete":
        draw()
        clear_ptrs()
        s.count(meetings=len(t.inorder()), height=t.height())
        s.step(f"<b>{info['z'].int.name}</b> is cancelled. INTERVAL-DELETE removes it and recomputes max on the "
               f"path to the root: 13:15 no longer appears anywhere.", phase="Delete",
               title="Cancel a meeting: max must be maintained", dur=3.0)
    elif event == "rotate":
        x, y = info["x"], info["y"]
        draw()
        clear_ptrs()
        ptr("py", y, "y", style="blue")
        s.step(f"Red-black fixup rotates at {span(x.int)}. Only two maxes change: y takes x's old max, and x is "
               f"recomputed from its interval and children. O(1) work.", dur=2.6)


def query(q, title, phase):
    state["q"] = q
    draw()
    clear_ptrs()
    s.label("qt", 40, 117, f"Query: {q.name} {span(q)}", size=17, style="red", weight=700)
    revive("qt")
    s.count(visited=0, height=t.height())
    s.step(f"INTERVAL-SEARCH for <b>{span(q)}</b> starts at the root and follows <i>one</i> path, choosing a side "
           f"with the left child's max.", phase=phase, title=title, dur=2.4)
    hit = t.interval_search(q)
    state["most"] = max(state.get("most", 0), t.visited)
    return hit


t.on_step = hook
query(MAINTENANCE, f"INTERVAL-SEARCH({span(MAINTENANCE)})", "Search")
s.remove("qt")
query(FREE_SLOT, f"INTERVAL-SEARCH({span(FREE_SLOT)})", "Search")
s.remove("qt")

# ------------------------------------------------------------------ all overlaps for the fire drill
t.on_step = None
draw()
hits = t.interval_search_all(FIRE_DRILL)
s.label("qt", 40, 117, f"Query: {FIRE_DRILL.name} {span(FIRE_DRILL)}", size=17, style="red", weight=700)
revive("qt")
for x in t.inorder():
    if x.int in hits:
        s.set(nid(x), style="chosen")
        ptr("ph" + nid(x), x, "affected", style="red")
s.step(f"To list <i>every</i> clash, prune any subtree whose max ends before the drill starts. The "
       f"{FIRE_DRILL.name.lower()} {span(FIRE_DRILL)} affects <b>{' and '.join(h.name for h in hits)}</b>.",
       phase="All clashes", title="Every meeting the fire drill interrupts", dur=3.2)
s.remove("qt")
clear_ptrs()

# ------------------------------------------------------------------ cancel and re-ask
t.on_step = hook
lunch = [b for b in bookings if b.name == "Lunch & learn"][0]
draw()
ptr("pl", t.find(lunch), "cancelled", style="red")
s.step(f"Now {lunch.name} ({span(lunch)}) is cancelled. Removing it can change the max of every ancestor.",
       phase="Delete", title="Cancel a meeting: max must be maintained", dur=2.4)
t.delete(t.find(lunch))
query(MAINTENANCE, f"INTERVAL-SEARCH({span(MAINTENANCE)}) again", "Search")
s.remove("qt")
t.on_step = None
draw()
clear_ptrs()
s.count(meetings=len(t.inorder()), height=t.height(), visited=t.visited)
last = expected[-1].split(": ", 1)[1]
s.step(f"Maintenance window <b>{span(MAINTENANCE)}</b> is now free. No search visited more than "
       f"{state['most']} of the {len(bookings)} meetings, and every update kept the max fields right in O(lg n).", phase="Done",
       title="Clash checks in O(lg n)", dur=3.8, still=True)
assert last.startswith(f"IT maintenance {span(MAINTENANCE)} free"), last

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
