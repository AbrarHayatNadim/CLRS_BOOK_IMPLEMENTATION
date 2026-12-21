"""Animation trace for the binary search tree, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x, tree_layout  # noqa: E402
from bst import BST, load  # noqa: E402

rows = load(HERE.parent / "data" / "fx_rates.csv")
rate = dict(rows)
s = Scene("Binary search tree")
t = BST()
float_pos = {}          # detached nodes (mid-delete) drawn here


def layout():
    """tree_layout with a phantom slot for every missing child, so left/right stay visible."""
    if t.root is None:
        return {}
    kids, k = {}, [0]

    def walk(x):
        ids = []
        for c in (x.left, x.right):
            if c is None:
                k[0] += 1
                ids.append(f"_nil{k[0]}")
            else:
                ids.append(c.key)
                walk(c)
        kids[x.key] = ids
    walk(t.root)
    pos = tree_layout(t.root.key, kids, y0=165, dy=92, x_left=80, x_right=1200)
    return {v: p for v, p in pos.items() if not v.startswith("_nil")}


def draw(style=None):
    """Move every node to its new place and rebuild edges from the real parent pointers."""
    pos = layout()
    live = set()
    for x in list(t.inorder()) + [n for n in extra]:
        key = x.key
        live.add(key)
        px, py = pos.get(key, float_pos.get(key, (0, 0)))
        if key in s.el:
            s.set(key, x=px, y=py)
        else:
            s.node(key, px, py, key, r=30)
        if style:
            s.set(key, style=style)
        if x.p is not None and (x is x.p.left or x is x.p.right) and key in pos:
            s.edge("e" + key, x.p.key, key)
            s.show("e" + key)
        elif "e" + key in s.el:
            s.remove("e" + key)
    for e in [i for i in s.el if s.el[i]["kind"] == "node" and i not in live]:
        s.remove(e, "e" + e)


extra = []
s.label("ttl", 640, 140, "Rate board: MYR per unit (illustrative)", size=20, anchor="middle", weight=700)
for i, (code, r) in enumerate(rows):
    s.box("in" + code, row_x(10, i, 104, 10), 300, code, sub=r, w=104, h=74)
s.label("hint", 640, 450, "Arrival order: the desk starts quoting these 10 currencies one by one.", size=18,
        anchor="middle", style="muted")
s.step("An FX desk keeps a rate board keyed by currency code. It must <b>look up, page through, add and drop</b> codes "
       "quickly, always in alphabetical order.", phase="Problem", title="An FX rate board keyed by currency code",
       dur=3.4, still=True)
s.remove("ttl", "hint", *["in" + c for c, _ in rows])
s.label("queue", 70, 110, "", size=16, style="muted")

# ------------------------------------------------------------------ build by TREE-INSERT
mode = {"m": "insert", "path": []}


def reset_styles():
    for x in t.inorder():
        s.set(x.key, style="default")


def hook(event, node, other):
    m = mode["m"]
    if event == "compare":
        mode["path"].append(node.key)
        if m == "search":
            reset_styles()
            for k in mode["path"][:-1]:
                s.set(k, style="muted")
            s.set(node.key, style="active")
            s.pointer("px", node.key, "x", side="top")
            s.count(comparisons=t.stats.comparisons)
            target = mode["target"]
            if target == node.key:
                s.set(node.key, style="done")
                s.step(f"<b>{target} = {node.key}</b>: found after {t.stats.comparisons} comparisons. "
                       f"Rate {rate[target]} MYR.", dur=2.4, still=True)
            else:
                d = "left" if target < node.key else "right"
                s.step(f"{target} {'&lt;' if d == 'left' else '&gt;'} {node.key}, so the code can only be in the "
                       f"<b>{d}</b> subtree. Half the board is ruled out.", dur=1.6)
    elif event == "insert" and m == "insert":
        draw()
        reset_styles()
        for k in mode["path"]:
            s.set(k, style="active")
        s.set(node.key, style="chosen")
        s.count(comparisons=t.stats.comparisons)
        if other is None:
            cap = f"<b>{node.key}</b> arrives first and becomes the root."
        else:
            side = "left" if node is other.left else "right"
            cap = (f"<b>{node.key}</b> walks down {' &rarr; '.join(mode['path'])} and hangs as the <i>{side}</i> child "
                   f"of {other.key}: smaller keys go left, larger go right.")
        mode["path"] = []
        s.step(cap, phase="Insert", title="TREE-INSERT: walk down, attach at a nil spot", dur=2.0 if len(t.keys()) < 5 else 1.4,
               still=len(t.keys()) == 10)


t.on_step = hook
for i, (code, r) in enumerate(rows):
    s.set("queue", text="Waiting: " + " ".join(c for c, _ in rows[i + 1:]) if i < 9 else "")
    t.insert(code, r)
reset_styles()
s.remove("queue")

# ------------------------------------------------------------------ search
mode.update(m="search", path=[], target="IDR")
t.stats.comparisons = 0
s.count(comparisons=0)
s.step("A dealer asks for the <b>IDR</b> rate. TREE-SEARCH starts at the root and goes left or right at each code.",
       phase="Search", title="TREE-SEARCH(IDR): one path from the root", dur=2.2)
t.search("IDR")
s.remove("px")
mode.update(path=[], target="CHF")
t.stats.comparisons = 0
mode["m"] = "quiet"
miss = t.search("CHF")
reset_styles()
path = mode["path"]
for k in path:
    s.set(k, style="muted")
s.set(path[-1], style="red")
s.count(comparisons=t.stats.comparisons)
s.step(f"<b>CHF</b> is not quoted: the walk {' &rarr; '.join(path)} falls off the tree at a nil child after "
       f"{t.stats.comparisons} comparisons. Cost is O(h), never more than the height.", dur=2.8)
reset_styles()

# ------------------------------------------------------------------ minimum and successor
mode.update(m="quiet", path=[])
mins = []
t.on_step = lambda e, n, o: mins.append(n.key) if e == "min" else None
first = t.minimum()
s.counters = {"codes": len(t.keys()), "height": t.height()}
for k in mins:
    s.set(k, style="active")
s.set(first.key, style="done")
s.step(f"The first code on the board is the <b>leftmost</b> node: keep going left from the root. "
       f"TREE-MINIMUM gives <b>{first.key}</b>.", phase="Page", title="TREE-MINIMUM and TREE-SUCCESSOR", dur=2.4)
reset_styles()

t.on_step = None
x = t.search("JPY")
ups = []
t.on_step = lambda e, n, o: ups.append(n.key) if e == "up" else None
succ = t.successor(x)
s.set("JPY", style="active")
s.pointer("pj", "JPY", "next after JPY?")
s.step("Paging: what comes <b>after JPY</b>? JPY has no right subtree, so the answer is an ancestor.", dur=2.2)
s.set(ups[0], style="muted")
s.step(f"Climb to {ups[0]}: JPY was its <i>right</i> child, so {ups[0]} is smaller. Keep climbing.", dur=2.0)
s.set(ups[1], style="done")
s.step(f"Climb to <b>{succ.key}</b>: we arrived from its <i>left</i> subtree, so {succ.key} is the first larger code. "
       f"Successor(JPY) = <b>{succ.key}</b>.", dur=2.6, still=True)
s.remove("pj")
reset_styles()

# ------------------------------------------------------------------ delete JPY (one child)
t.on_step = None
z = t.search("JPY")
s.set("JPY", style="red")
s.set("GBP", style="blue")
s.step("The desk stops quoting <b>JPY</b>. It has only a left child (GBP), so TRANSPLANT lifts that subtree into JPY's place.",
       phase="Delete", title="TREE-DELETE(JPY): one child", dur=2.6)
t.delete(z)
draw()
s.count(codes=len(t.keys()), height=t.height())
s.step("GBP and IDR move up one level; the in-order sequence is unchanged apart from JPY.", dur=2.0)
reset_styles()

# ------------------------------------------------------------------ delete KRW (two children)
z = t.search("KRW")
y = t.minimum(z.right)
s.set("KRW", style="red")
s.set("THB", style="muted")
s.set(y.key, style="chosen")
s.pointer("py", y.key, "successor y", side="top")
s.step(f"Now drop <b>KRW</b>, the root. It has two children, so its successor <b>{y.key}</b> (leftmost in the right subtree) "
       f"will take its place.", title="TREE-DELETE(KRW): two children", dur=2.8)

kx, ky = s.el["KRW"]["x"], s.el["KRW"]["y"]


def del_hook(event, node, other):
    if event == "transplant" and node.key == y.key:
        extra.append(node)
        float_pos[node.key] = (kx + 160, ky - 45)
        draw()
        s.set("py", side="bottom")
        s.step(f"TRANSPLANT({y.key}, its right child): {y.key} is unhooked; its right child (none here) takes its old spot.",
               dur=2.2)
    elif event == "link" and other is not None and other.key == "THB":
        draw()
        s.edge("eTHB", y.key, "THB")
        s.step(f"{y.key} adopts KRW's right subtree (THB): every code there is larger than {y.key}.", dur=2.0)
    elif event == "delete":
        extra.clear()
        s.remove("py")
        draw()
        s.set(y.key, style="done")
        s.step(f"TRANSPLANT(KRW, {y.key}) and {y.key} takes KRW's left subtree. <b>{y.key}</b> is the new root.", dur=2.4)


t.on_step = del_hook
t.delete(z)
t.on_step = None
reset_styles()
for x in t.inorder():
    s.set(x.key, style="done")
s.count(codes=len(t.keys()), height=t.height())
s.step(f"Board now: <b>{' '.join(t.keys())}</b>, height {t.height()}. Every operation followed one root-to-leaf path: "
       f"O(h) time.", phase="Done", title="Rate board after the updates", dur=3.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
