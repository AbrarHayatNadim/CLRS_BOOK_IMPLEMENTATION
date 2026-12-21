"""Animation trace for the disjoint-set forest, driven by the real UNION / LINK / FIND-SET hook.
Left: the customer records. Right: the forest; arrows point from a record to its parent, the root
of each tree is the customer's representative, and every node shows its rank."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from disjoint_set_forest import DisjointSetForest, load, resolve  # noqa: E402

records = load(HERE.parent / "data" / "customer_records.csv")
ids = [r[0] for r in records]
order = {r: k for k, r in enumerate(ids)}
s = Scene("Disjoint-set forest")
RY0, RDY = 118, 50                      # record rows
FX0, FX1, FY0, FDY, SP = 462, 1250, 200, 112, 84
state = {"ds": None}


def layout(ds):
    kids = {x: [] for x in ids}
    roots = []
    for x in ids:
        (roots if ds.p[x] == x else kids[ds.p[x]]).append(x)
    width = {}

    def w(x):
        width[x] = max(SP, sum(w(c) for c in kids[x]))
        return width[x]
    total = sum(w(r) for r in roots)
    pos = {}

    def place(x, left, depth):
        cx = left
        for c in kids[x]:
            place(c, cx, depth + 1)
            cx += width[c]
        pos[x] = (left + width[x] / 2, FY0 + depth * FDY)
    left = FX0 + (FX1 - FX0 - total) / 2
    for r in roots:
        place(r, left, 0)
        left += width[r]
    return pos


def draw(ds, style=None, edge_style=None):
    style, edge_style = style or {}, edge_style or {}
    pos = layout(ds)
    for x in ids:
        px, py = pos[x]
        s.node(f"n{x}", px, py, x, r=27, style=style.get(x, "default"))
        s.label(f"rk{x}", px - 31, py + 5, f"r{ds.rank[x]}", size=14, anchor="end", weight=800,
                style="red" if ds.rank[x] else "muted")
        if ds.p[x] != x:
            s.edge(f"e{x}", f"n{x}", f"n{ds.p[x]}", directed=True, style=edge_style.get(x, "default"))
            s.show(f"e{x}")
        elif f"e{x}" in s.el:
            s.hide(f"e{x}")
    roots = sum(ds.p[x] == x for x in ids)
    s.count(sets=roots, links=ds.links, compressed=ds.compressed)


def rows(hi=None, field=None):
    hi = hi or {}
    for k, (rec, src, email, phone) in enumerate(records):
        st = hi.get(rec)
        s.set(f"rb{rec}", style=st or "muted")
        s.set(f"re{rec}", style="active" if st and field == "email" else None)
        s.set(f"rp{rec}", style="active" if st and field == "phone" else None)


for k, (rec, src, email, phone) in enumerate(records):
    y = RY0 + k * RDY
    s.rect(f"rb{rec}", 30, y - 4, 410, 44, style="muted")
    s.label(f"rl{rec}", 44, y + 15, f"{rec}", size=17, weight=800)
    s.label(f"rs{rec}", 86, y + 15, src, size=13, style="muted", weight=700)
    s.label(f"re{rec}", 44, y + 34, email, size=13)
    s.label(f"rp{rec}", 260, y + 34, phone, size=13)
s.label("ft", (FX0 + FX1) / 2, 128, "customer forest   (arrow = parent pointer,  r = rank)", size=15, anchor="middle",
        weight=700, style="muted")
s.count(sets=0, links=0, compressed=0)

ctx = {"union": None, "finds": [], "compress": None, "n": 0}


def hook(event, info):
    ds = state["ds"]
    if event == "make_set":
        return
    if event == "union":
        ctx["union"], ctx["finds"], ctx["compress"] = info, [], None
        return
    if event == "find":
        ctx["finds"].append(info)
        return
    if event == "compress":
        u = ctx["union"]
        f = ctx["finds"][-1]
        path = f["path"]
        st = {x: "active" for x in path}
        st[f["root"]] = "chosen"
        # show the long path before it is compressed: draw parents as they were
        old = dict(ds.p)
        for y in info["nodes"]:
            old[y] = path[path.index(y) + 1]
        saved, ds.p = ds.p, old
        draw(ds, st, {x: "active" for x in path[:-1]})
        ds.p = saved
        rows({u["x"]: "active", u["y"]: "blue"}, u["field"])
        s.step(f"<b>{u['x']}</b> shares {u['field']} <i>{u['value']}</i> with {u['y']}. FIND-SET({f['x']}) walks "
               f"{' → '.join(path)}: <b>two hops</b> to the root. On the way it applies <i>path compression</i>.",
               phase=f"Union {ctx['n'] + 1}", title=f"FIND-SET({f['x']})", dur=3.2)
        draw(ds, st, {y: "red" for y in info["nodes"]})
        s.step(f"Path compression: {', '.join(info['nodes'])} now points <b>straight at the root {info['root']}</b>. "
               f"The next lookup is one hop; ranks are not changed.", title="Path compression", dur=3.0, still=True)
        ctx["compress"] = info
        return
    if event == "same":
        return
    if event == "link":
        u = ctx["union"]
        ctx["n"] += 1
        fx, fy = ctx["finds"][0], ctx["finds"][1]
        if not ctx["compress"]:
            # step A: show both FIND-SET walks on the forest before linking
            prev = dict(ds.p)
            prev[info["child"]] = info["child"]
            saved_rank = dict(ds.rank)
            if info.get("grew"):
                ds.rank[info["parent"]] -= 1
            saved, ds.p = ds.p, prev
            st = {x: "active" for x in fx["path"] + fy["path"]}
            st[fx["root"]] = st[fy["root"]] = "chosen"
            draw(ds, st)
            ds.p, ds.rank = saved, saved_rank
            rows({u["x"]: "active", u["y"]: "blue"}, u["field"])
            walk = lambda f: f["x"] if len(f["path"]) == 1 else " → ".join(f["path"])
            s.step(f"<b>{u['x']}</b> shares {u['field']} <i>{u['value']}</i> with {u['y']}: UNION({u['x']}, {u['y']}). "
                   f"FIND-SET gives the roots: {walk(fx)} and {walk(fy)}.", phase=f"Union {ctx['n']}",
                   title=f"UNION({u['x']}, {u['y']})", dur=2.8)
        c, p = info["child"], info["parent"]
        draw(ds, {c: "chosen", p: "blue"}, {c: "active"})
        rows({u["x"]: "active", u["y"]: "blue"}, u["field"])
        rc, rp = ds.rank[c], ds.rank[p]
        if info["grew"]:
            why = (f"Both roots had rank {rc}: LINK makes {c} a child of {p} and <b>{p}'s rank grows to {rp}</b>. "
                   f"A rank-k root always has at least 2<sup>k</sup> records.")
        else:
            why = (f"Union by rank: {c} (rank {rc}) hangs under the higher-ranked root {p} (rank {rp}), so the tree "
                   f"does not get taller.")
        s.step(why, phase=f"Union {ctx['n']}", title=f"LINK({c}, {p})", dur=3.0,
               still=(info["grew"] and rp == 2))


forest = DisjointSetForest()
state["ds"] = forest


def tap(event, info):
    if event == "make_set" and len(forest.p) == len(ids):
        draw(forest)
        rows()
        s.step("A bank holds <b>9 customer records</b> from four systems. Records that share an email or a phone "
               "belong to the same person, even indirectly. How many real customers are there?", phase="Problem",
               title="Merge duplicate customer records", dur=4.0, still=True)
        s.step("MAKE-SET for every record: <b>9 one-node trees</b>, each its own representative, rank 0.",
               phase="MAKE-SET", title="Every record starts alone", dur=2.6)
    hook(event, info)


forest.on_step = tap
ds, unions = resolve(records, ds=forest)


def root_of(x):                            # walk without compressing, so the picture shows the forest as built
    while ds.p[x] != x:
        x = ds.p[x]
    return x


by_root = {}
for x in ids:
    by_root.setdefault(root_of(x), []).append(x)
groups = sorted(by_root.values(), key=lambda g: (-len(g), order[g[0]]))
palette = ["done", "blue", "chosen"]
gst = {x: palette[k % 3] for k, g in enumerate(groups) for x in g}
draw(ds, gst)
rows({x: gst[x] for x in ids})
s.count(sets=len(groups), links=ds.links, compressed=ds.compressed)
s.step(f"<b>{len(groups)} real customers</b>: " + "; ".join("{" + ", ".join(g) + "}" for g in groups) +
       f". {ds.links} links, depth never above 2 thanks to union by rank and path compression.",
       phase="Done", title="9 records, 3 customers", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
