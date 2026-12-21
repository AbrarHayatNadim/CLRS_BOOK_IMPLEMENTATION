"""Animation trace for the B-tree, driven by the real implementation's hook.
Each node (a disk page) is a dashed rectangle holding its keys as cards; edges leave the parent from
the gap between the two keys that bound the child. The layout is recomputed from the real tree after
every change, so keys glide when a node splits and its median moves up."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from b_tree import T, BTree, load  # noqa: E402

rows = load(HERE.parent / "data" / "accounts.csv")
branch = {a: b for op, a, b in rows if op == "insert"}
s = Scene("B-tree")
KW, KH, PAD = 62, 42, 6                  # key card width/height, node padding
Y0, DY, GAPX = 200, 128, 34              # level y, level spacing, gap between sibling subtrees
tree = BTree(T)
NID = {}


def nid(x):
    if x not in NID:
        NID[x] = len(NID)
    return f"nd{NID[x]}"


def node_w(x):
    return max(1, x.n) * KW + 2 * PAD - 4


def layout():
    """Subtree widths bottom-up, then left x of every node; parents centred over their children."""
    width = {}

    def sw(x):
        if x.leaf:
            width[x] = node_w(x)
        else:
            width[x] = max(node_w(x), sum(sw(c) for c in x.c) + GAPX * (len(x.c) - 1))
        return width[x]
    sw(tree.root)
    pos = {}

    def place(x, left, depth):
        if x.leaf:
            pos[x] = (left + (width[x] - node_w(x)) / 2, Y0 + depth * DY)
            return
        kids_w = sum(width[c] for c in x.c) + GAPX * (len(x.c) - 1)
        cx = left + (width[x] - kids_w) / 2
        for c in x.c:
            place(c, cx, depth + 1)
            cx += width[c] + GAPX
        first, last = pos[x.c[0]], pos[x.c[-1]]
        mid = (first[0] + last[0] + node_w(x.c[-1])) / 2
        pos[x] = (mid - node_w(x) / 2, Y0 + depth * DY)
    place(tree.root, (1280 - width[tree.root]) / 2 + 40, 0)
    return pos


def draw(node_style=None, key_style=None):
    """Glide every node, key, anchor and edge to the real tree's layout."""
    node_style, key_style = node_style or {}, key_style or {}
    pos = layout()
    live = set()
    for x, (px, py) in pos.items():
        i = nid(x)
        live.add(i)
        s.rect(i, px, py, node_w(x), KH + 2 * PAD, style=node_style.get(x, "blue"))
        s.show(i)
        for j, k in enumerate(x.keys):
            s.box(f"k{k}", px + PAD + j * KW, py + PAD, str(k), w=KW - 4, h=KH, style=key_style.get(k, "default"))
        for j, ch in enumerate(x.c):
            a = f"an{i}_{j}"
            s.label(a, px + PAD + j * KW - 2, py + KH + 2 * PAD, "", size=1)
            live.add(a)
            s.edge(f"e{nid(ch)}", a, nid(ch), style="muted")
            live.add(f"e{nid(ch)}")
    for e in list(s.el):
        if (e.startswith("nd") or e.startswith("an") or (e.startswith("e") and e[1:3] == "nd")) and e not in live:
            s.remove(e)
    s.count(height=tree.height(), splits=tree.stats.splits, disk_reads=tree.stats.disk_reads,
            disk_writes=tree.stats.disk_writes)


def clear_ptr():
    if "px" in s.el:
        s.remove("px")


def ptr(x, text):
    s.pointer("px", nid(x), text, side="top", style="active")
    s.el["px"].pop("_drop", None)
    s.el["px"]["o"] = 1


# ------------------------------------------------------------------ problem
for j, (op, a, b) in enumerate(rows):
    s.box(f"op{j}", row_x(len(rows), j, 74, 8), 100, str(a), sub=op, w=74, h=50,
          style="default" if op == "insert" else "muted")
draw()
s.label("lg0", 680, 278, "empty root page (B-TREE-CREATE)", size=14, anchor="middle", style="muted", weight=700)
s.label("lg1", 640, 330, "Each node is one disk page holding 1 to 3 account numbers (minimum degree t = 2).",
        size=18, anchor="middle", weight=600)
s.label("lg2", 640, 362, "All leaves sit at the same depth, so every lookup reads at most height + 1 pages.",
        size=18, anchor="middle", weight=600)
s.step("A bank's core system indexes accounts by number. The index lives on disk, where a page read is slow, "
       "so it uses a <b>B-tree</b>: wide nodes, very short height. Insert 12 new accounts, then run 2 lookups.",
       phase="Problem", title="A disk-based account index", dur=4.2, still=True)
s.remove("lg0", "lg1", "lg2")

ctx = {"op": 0, "k": None}


def hook(event, info):
    if event == "insert":
        k = info["k"]
        ctx["k"] = k
        j = ctx["op"]
        if j:
            s.set(f"op{j - 1}", style="done")
        s.set(f"op{j}", style="active")
        s.box(f"k{k}", 40, Y0 + 6, str(k), w=KW - 4, h=KH, style="chosen")
        s.label("klab", 40, Y0 - 8, "new key", size=13, weight=700, style="active")
        s.el["klab"].pop("_drop", None)
        s.el["klab"]["o"] = 1
        ctx["op"] += 1
    elif event == "new_root":
        pass                                          # shown together with the split that follows
    elif event == "split":
        x, y, z, med = info["x"], info["y"], info["z"], info["median"]
        draw(node_style={y: "red", z: "red", x: "active"}, key_style={med: "blue"})
        clear_ptr()
        root_split = x is tree.root and len(x.keys) == 1 and x.c[0] is y
        if root_split:
            cap = (f"The root page is full, so <i>B-TREE-SPLIT-ROOT</i> makes a new root and splits the old one: median "
                   f"<b>{med}</b> moves up. This is the only way a B-tree gets taller, so all leaves stay level.")
        else:
            cap = (f"On the way down to place {ctx['k']}, the child page is full: <i>SPLIT-CHILD</i> moves its median "
                   f"<b>{med}</b> up into the parent. The parent surely has room: a full parent would already have been split.")
        s.step(cap, phase=f"Insert {ctx['k']}", title="B-TREE-SPLIT-CHILD: split a full page", dur=3.4,
               still=root_split)
    elif event == "descend":
        x, i = info["x"], info["i"]
        draw(node_style={x: "active"})
        ptr(x.c[i], "next page")
        lo = x.keys[i - 1] if i > 0 else None
        hi = x.keys[i] if i < x.n else None
        rng = (f"between {lo} and {hi}" if lo is not None and hi is not None else
               (f"below {hi}" if hi is not None else f"above {lo}"))
        s.step(f"{ctx['k']} is {rng}: DISK-READ child {i + 1} of this page.", phase=f"Insert {ctx['k']}",
               title="B-TREE-INSERT-NONFULL: walk down", dur=1.3)
    elif event == "leaf_insert":
        x, k = info["x"], info["k"]
        draw(node_style={x: "active"}, key_style={k: "chosen"})
        clear_ptr()
        s.remove("klab")
        s.step(f"Leaf page has room: insert account <b>{k}</b> ({branch[k]}) in sorted position and DISK-WRITE "
               f"the page.", phase=f"Insert {k}", title=f"B-TREE-INSERT {k}", dur=1.5)
    elif event == "search_visit":
        x, k, i = info["x"], info["k"], info["i"]
        draw(node_style={x: "active"}, key_style={kk: "active" for kk in x.keys})
        ptr(x, f"page {tree.last_visits}")
        s.step(f"Page {tree.last_visits}: compare {k} with keys {', '.join(map(str, x.keys))}. "
               + ("Match." if i < x.n and x.keys[i] == k else ("Leaf reached." if x.leaf else f"Follow child {i + 1}.")),
               phase=f"Search {k}", title=f"B-TREE-SEARCH {k}", dur=1.6)
    elif event == "found":
        x, k = info["x"], info["k"]
        draw(node_style={x: "done"}, key_style={k: "done"})
        s.step(f"Found account <b>{k}</b> ({branch[k]}) after reading <b>{tree.last_visits} pages</b>, "
               f"height + 1. Each page holds up to 3 keys, so a real index with t ≈ 100 needs only 3 or 4 reads "
               f"for millions of accounts.", dur=3.6, still=True)
    elif event == "not_found":
        x, k = info["x"], info["k"]
        draw(node_style={x: "red"})
        s.step(f"Leaf reached and {k} is not in it: <b>no such account</b>, decided after {tree.last_visits} "
               f"page reads.", dur=2.6)


tree.on_step = hook
for op, a, b in rows:
    if op == "insert":
        tree.insert(a)
s.set(f"op{ctx['op'] - 1}", style="done")
build = (tree.stats.splits, tree.stats.disk_reads, tree.stats.disk_writes)
for j, (op, a, b) in enumerate(rows):
    if op == "search":
        s.set(f"op{j}", style="active")
        if j > ctx["op"]:
            s.set(f"op{j - 1}", style="done")
        tree.search(a)
        s.set(f"op{j}", style="done")
clear_ptr()
draw(key_style={k: "done" for k in tree.inorder()})
st = tree.stats
s.step(f"12 accounts in <b>{sum(len(l) for l in tree.nodes_by_level())} pages</b>, height {tree.height()}. "
       f"Building the index took {build[0]} splits, {build[1]} page reads and {build[2]} page writes; "
       f"every lookup reads at most {tree.height() + 1} pages.", phase="Done", title="A balanced, shallow index",
       dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
