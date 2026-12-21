"""Animation trace for the red-black tree, driven by the real implementation's hook.
Red nodes use style "red"; black nodes are drawn with the dark-blue style "blue" (see the legend)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, tree_layout  # noqa: E402
from red_black_tree import RED, RBTree, fmt, load  # noqa: E402

events = load(HERE.parent / "data" / "bid_book.csv")
s = Scene("Red-black tree")
t = RBTree()
NIL_POS = {}


def nid(x):
    return f"n{x.key}"


def layout():
    kids = {}

    def walk(x):
        ids = []
        for side, c in (("L", x.left), ("R", x.right)):
            if c is t.nil:
                ids.append(f"_nil_{x.key}_{side}")
            else:
                ids.append(nid(c))
                walk(c)
        kids[nid(x)] = ids
    if t.root is t.nil:
        return {}
    walk(t.root)
    pos = tree_layout(nid(t.root), kids, y0=165, dy=88, x_left=230, x_right=1230)
    NIL_POS.clear()
    NIL_POS.update({k: v for k, v in pos.items() if k.startswith("_nil")})
    return {k: v for k, v in pos.items() if not k.startswith("_nil")}


def draw():
    """Glide nodes to the layout of the real tree; colours come from the real nodes."""
    pos = layout()
    live = set()
    for x in t.inorder():
        i = nid(x)
        live.add(i)
        px, py = pos[i]
        st = "red" if x.color == RED else "blue"
        if i in s.el:
            s.set(i, x=px, y=py, style=st)
        else:
            s.node(i, px, py, fmt(x.key), r=31, style=st)
        if x.p is not t.nil:
            s.edge("e" + i, nid(x.p), i)
        elif "e" + i in s.el:
            s.remove("e" + i)
    for e in [i for i in s.el if s.el[i]["kind"] == "node" and i.startswith("n") and i not in live]:
        s.remove(e, "e" + e)
    s.count(rotations=t.stats.rotations, recolourings=t.stats.recolors)


def ptr(name, x, text, side="top", style="active"):
    if x is None or x is t.nil:
        return
    s.pointer(name, nid(x), text, side=side, style=style)
    revive(name)


def revive(*ids):
    """Re-show an element that was removed earlier in the same step."""
    for i in ids:
        s.el[i].pop("_drop", None)
        s.el[i]["o"] = 1


def clear_ptrs():
    for p in [i for i in s.el if s.el[i]["kind"] == "ptr"]:
        s.remove(p)


# ------------------------------------------------------------------ order-flow column and legend
s.label("flowt", 40, 112, "Order flow", size=15, weight=700, style="blue")
for i, (a, p, lots) in enumerate(events):
    txt = ("+ " if a == "add" else "− ") + fmt(p)
    s.box(f"ev{i}", 40, 124 + i * 44, txt, w=120, h=38, style="default" if a == "add" else "red")
s.node("lg_r", 1000, 112, "", r=9, style="red")
s.label("lg_rt", 1016, 117, "red node", size=14, style="red", weight=700)
s.node("lg_b", 1110, 112, "", r=9, style="blue")
s.label("lg_bt", 1126, 117, "black node", size=14, style="blue", weight=700)
s.label("ttl", 730, 250, "Bid side of the order book (price levels in RM)", size=20, anchor="middle", weight=700)
s.label("p1", 730, 300, "+ price: a new bid level appears (RB-INSERT)", size=17, anchor="middle")
s.label("p2", 730, 330, "− price: every order at that level is filled or cancelled (RB-DELETE)", size=17,
        anchor="middle")
s.label("p3", 730, 370, "The best bid is the maximum key; each update must stay O(lg n).", size=17, anchor="middle",
        style="muted")
s.step("An exchange keeps each stock's bid price levels in a sorted tree. Levels appear and vanish all day, "
       "so the tree must <b>stay balanced</b> on its own.", phase="Problem", title="Order book price levels", dur=3.6,
       still=True)
s.remove("ttl", "p1", "p2", "p3")
rules = ["1. Every node is red or black.", "2. The root is black.", "3. Every leaf (T.nil) is black.",
         "4. A red node has two black children.", "5. Every root-to-nil path has the same number of black nodes."]
for i, r in enumerate(rules):
    s.label(f"r{i}", 300, 220 + i * 40, r, size=18, weight=600 if i >= 3 else 500,
            style="red" if i == 3 else ("blue" if i == 4 else None))
s.step("Five colour rules. Rules 4 and 5 together force height ≤ 2 lg(n + 1): no path is more than twice "
       "as long as another.", phase="Plan", title="The red-black properties", dur=3.6)
s.remove(*[f"r{i}" for i in range(5)])

cur = {"ev": -1, "detail": True}
QUIET_INSERT = {960: "Its parent is black, so no rule breaks: nothing to fix.",
                968: "Parent 9.66 is black: no fix needed.",
                961: "Parent 9.60 is black: no fix needed.",
                963: "Parent 9.68 is black: no fix needed."}


def hook(event, info):
    if event == "insert":
        z = info["z"]
        draw()
        clear_ptrs()
        ptr("pz", z, "z")
        k = z.key
        if k in QUIET_INSERT:
            s.step(f"Add level <b>{fmt(k)}</b> as a red leaf. {QUIET_INSERT[k]}", phase="Insert",
                   title=f"RB-INSERT {fmt(k)}", dur=1.6)
        elif z.p is t.nil:
            s.step(f"First level <b>{fmt(k)}</b> enters as a <i>red</i> node, but it is the root.", phase="Insert",
                   title=f"RB-INSERT {fmt(k)}", dur=1.8)
        else:
            u = z.p.p.right if z.p is z.p.p.left else z.p.p.left
            ptr("pu", u, "uncle y")
            ucol = "red" if u.color == RED else "black (nil)" if u is t.nil else "black"
            s.step(f"New level <b>{fmt(k)}</b> enters red under red {fmt(z.p.key)}: <b>rule 4 breaks</b>. "
                   f"The uncle is {ucol}, which decides the case.", phase="Insert", title=f"RB-INSERT {fmt(k)}",
                   dur=2.4)
    elif event == "case":
        n, z = info["n"], info["z"]
        draw()
        clear_ptrs()
        if n == 1:
            ptr("pz", z.p.p, "new z")
            s.step(f"<b>Case 1</b> (uncle red): recolour parent and uncle black, grandparent "
                   f"{fmt(z.p.p.key)} red. Black heights are unchanged; the problem moves two levels up.",
                   phase="Fix: case 1", dur=2.8, still=(z.key == 959))
        elif n == 2:
            ptr("pz", z, "z")
            ptr("pp", z.p, "parent")
            s.step(f"<b>Case 2</b> (uncle black, z is an <i>inner</i> child): rotate at the parent "
                   f"{fmt(z.p.key)} to line z up with its grandparent.", phase="Fix: case 2", dur=2.6)
        else:
            ptr("pz", z, "z")
            ptr("pg", z.p.p, "grandparent", side="top", style="blue")
            s.step(f"<b>Case 3</b> (uncle black, outer child): parent {fmt(z.p.key)} turns black and "
                   f"grandparent {fmt(z.p.p.key)} red, then rotate at the grandparent.", phase="Fix: case 3", dur=2.6)
    elif event == "rotate":
        x, y = info["x"], info["y"]
        draw()
        clear_ptrs()
        if "NIL" in s.el:
            show_nil()
        s.step(f"{info['dir'].upper()}-ROTATE at {fmt(x.key)}: {fmt(y.key)} moves up, {fmt(x.key)} becomes its "
               f"child. In-order (price) order is unchanged.", dur=2.2,
               still=(t.stats.rotations == 2))
    elif event == "root_black":
        draw()
        clear_ptrs()
        s.step("The root is red: colour it <b>black</b> (rule 2). This adds one to every path's black count, "
               "so rule 5 still holds.", dur=2.0)
    elif event == "delete":
        z = info["z"]
        clear_ptrs()
        ptr("pz", z, "z")
        if z.left is not t.nil and z.right is not t.nil:
            ptr("py", t.minimum(z.right), "successor y", side="top", style="blue")
        s.step(f"All bids at <b>{fmt(z.key)}</b> are gone. Remove the level; it has two children, so its "
               f"successor replaces it.", phase="Delete", title=f"RB-DELETE {fmt(z.key)}", dur=2.6)
    elif event == "removed":
        draw()
        clear_ptrs()
        y = info["y"]
        if info["black"]:
            show_nil()
            s.step(f"{fmt(y.key)} moved up and took z's colour, but a <b>black</b> node left its old spot. "
                   f"That path is one black short: x is <i>doubly black</i>.", dur=2.8)
    elif event == "dcase":
        n, w = info["n"], info["w"]
        draw()
        clear_ptrs()
        show_nil()
        ptr("pw", w, "sibling w", side="top", style="blue")
        txt = {1: "<b>Case 1</b> (sibling w red): recolour w black and the parent red, then rotate, so x gets a "
                  "black sibling.",
               2: "<b>Case 2</b> (w black, both its children black): colour w red, which pushes the extra black up "
                  "to the parent.",
               3: "<b>Case 3</b> (w black, its far child black): recolour and rotate at w so the far child becomes "
                  "red.",
               4: "<b>Case 4</b> (w black, far child red): w takes the parent's colour, parent and far child turn "
                  "black; rotate at the parent. Done."}[n]
        s.step(txt, phase=f"Fix: case {n}", dur=2.8, still=(n == 4))
        if n == 2 and info["x"].p.color == RED:
            cur["red_up"] = info["x"].p
    elif event == "fixed":
        up = cur.pop("red_up", None)
        if up is not None:
            draw()
            clear_ptrs()
            ptr("pu", up, "x")
            s.remove("NIL", "eNIL")
            s.step(f"The extra black reached <b>{fmt(up.key)}</b>, which was red: colour it black and the "
                   f"missing black is restored. Done.", phase="Fix: case 2", dur=2.4)
        draw()
        clear_ptrs()
        s.remove("NIL", "eNIL")


def show_nil():
    xp = t.nil.p
    side = "L" if t.nil is xp.left else "R"
    px, py = NIL_POS.get(f"_nil_{xp.key}_{side}", (0, 0))
    if "NIL" in s.el:
        s.set("NIL", x=px, y=py)
    else:
        s.node("NIL", px, py, "nil", r=20, style="blue")
    s.edge("eNIL", nid(xp), "NIL", style="muted")
    s.pointer("px", "NIL", "x", side="bottom", style="active")
    revive("NIL", "eNIL", "px")


t.on_step = hook
for i, (a, p, lots) in enumerate(events):
    if i > 0:
        s.set(f"ev{i - 1}", style="muted")
    s.set(f"ev{i}", style="active")
    if a == "add":
        t.insert(p, lots)
    else:
        t.delete(t.search(p))
s.set(f"ev{len(events) - 1}", style="muted")
t.on_step = None
draw()
best = t.maximum()
s.pointer("pbest", nid(best), "best bid", side="top", style="done")
s.count(rotations=t.stats.rotations, recolourings=t.stats.recolors, height=t.height())
s.step(f"Best bid <b>RM{fmt(best.key)} × {best.value} lots</b>. 10 updates cost {t.stats.rotations} rotations; "
       f"every root-to-nil path has black-height {t.black_height()} and the height is {t.height()}.",
       phase="Done", title="Balanced order book", dur=3.8, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
