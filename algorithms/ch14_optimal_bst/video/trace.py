"""Animation trace for the optimal binary search tree, driven by the real implementation's hook.
Top: words and misses with their weights (searches per 100 lookups). Left: the table e[i, j] with
root[i, j] as the small line (CLRS indices). Right: the candidate roots, then the finished tree."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x, tree_layout  # noqa: E402
from optimal_bst import (Counter, construct_optimal_bst, load, middle_tree, optimal_bst, per_lookup,  # noqa: E402
                         tree_cost)

d = load(HERE.parent / "data" / "spellcheck_lookups.csv")
words, p, q = d.words, d.p, d.q
n, total = len(words), sum(d.p) + sum(d.q)
TW = 100
CW, CH, GX, GY = 96, 48, 8, 8
X0, Y0 = 110, 204
PX = 772                                    # right panel


def cell(i, j):
    return f"e{i}_{j}"


def gx(j):
    return X0 + j * (CW + GX)


def gy(i):
    return Y0 + (i - 1) * (CH + GY)


s = Scene("Optimal binary search tree")
for t in range(2 * n + 1):                  # d0 k1 d1 k2 ... kn dn
    x = row_x(2 * n + 1, t, TW, 6)
    if t % 2 == 0:
        k = t // 2
        s.box(f"d{k}", x, 96, f"miss {q[k]}", sub=f"d{k} · {d.misses[k]}", w=TW, h=52, style="muted")
    else:
        k = t // 2 + 1
        s.box(f"k{k}", x, 96, words[k - 1], sub=f"{p[k - 1]} per 100", w=TW, h=52)
s.label("intro1", 640, 300, "Search frequency per 100 lookups (illustrative)", size=24, anchor="middle", weight=800)
s.label("intro2", 640, 340, "Words are keys k1…k5; d0…d5 are misses: words that fall between two keys.",
        size=18, anchor="middle", style="muted")
s.label("intro3", 640, 400, "Which BST makes the average lookup cheapest?", size=22, anchor="middle", weight=700,
        style="blue")
s.step(f"A spell-checker for banking chat stores <b>{n} words</b> in a BST. <i>card</i> is searched far more often "
       f"than <i>fee</i>, and misses matter too. Frequent words should sit near the root.",
       phase="Problem", title="A lookup tree for a spell-checker", dur=3.6, still=True)

s.remove("intro1", "intro2", "intro3")
for j in range(n + 1):
    s.label(f"hj{j}", gx(j) + CW / 2, Y0 - 10, f"j = {j}", size=14, anchor="middle", weight=700)
for i in range(1, n + 2):
    s.label(f"hi{i}", X0 - 14, gy(i) + CH / 2 + 5, f"i = {i}", size=14, anchor="end", weight=700)
    for j in range(i - 1, n + 1):
        empty = j == i - 1
        s.box(cell(i, j), gx(j), gy(i), str(q[i - 1]) if empty else "", sub=f"only d{i - 1}" if empty else f"e[{i},{j}]",
              w=CW, h=CH, style="default" if empty else "muted")
s.step("e[i, j] = expected cost (× 100) of the best tree for keys ki…kj. With no keys, a search just "
       "reaches the miss d(i−1) at depth 0, so <b>e[i, i−1] = q</b>. OPTIMAL-BST then fills larger ranges.",
       phase="Plan", title="OPTIMAL-BST: small key ranges first", dur=3.4)

cnt = Counter()
tries = []
panel = []


def reset():
    for i in range(1, n + 2):
        for j in range(i - 1, n + 1):
            if s.el[cell(i, j)]["text"] != "":
                s.set(cell(i, j), style="default")
    for k in range(1, n + 1):
        s.set(f"k{k}", style="default")
    for k in range(n + 1):
        s.set(f"d{k}", style="muted")


def show_panel(i, j, w, best_r, e):
    s.remove(*panel)
    panel.clear()
    s.label("pt", PX, 214, f"e[{i},{j}]: try each root (w = {w})", size=17, weight=800)
    panel.append("pt")
    for k, (r, t) in enumerate(tries):
        lid = f"pl{i}_{j}_{r}"
        s.label(lid, PX, 252 + k * 32,
                f"{words[r - 1]}: {e[i][r - 1]} + {e[r + 1][j]} + {w} = {t}" + ("   ✓" if r == best_r else ""),
                size=16, weight=800 if r == best_r else 500, style="done" if r == best_r else "default")
        panel.append(lid)


def highlight(i, j, r):
    reset()
    s.set(cell(i, j), style="active")
    s.set(cell(i, r - 1), style="blue")
    s.set(cell(r + 1, j), style="blue")
    for k in range(i, j + 1):
        s.set(f"k{k}", style="blue")
    s.set(f"k{r}", style="chosen")


def hook(event, i, j, r, t, e, w, root):
    l = j - i + 1
    s.count(size=l, checks=cnt.checks)
    if event == "try":
        tries.append((r, t))
        return
    s.set(cell(i, j), text=str(t), sub=f"root {words[r - 1]}", style="done")
    last = i == n - l + 1
    if (i, j) in ((1, 1), (1, 2), (1, n)):
        highlight(i, j, r)
        show_panel(i, j, w[i][j], r, e)
        if (i, j) == (1, 1):
            cap = (f"One key, <i>{words[0]}</i>: it is the root and both misses hang below it. "
                   f"e[1,1] = e[1,0] + e[2,1] + w(1,1) = <b>{t}</b>. Adding w puts every search one level deeper.")
            ph, ti, du, st = "Size 1", "e[1,1]: a single key", 3.2, False
        elif (i, j) == (1, 2):
            loser = max(tries, key=lambda x: x[1])
            cap = (f"Keys <i>{words[0]}</i> and <i>{words[1]}</i>: rooting at <b>{words[r - 1]}</b> costs {t}, "
                   f"rooting at {words[loser[0] - 1]} costs {loser[1]}. The busier word goes on top.")
            ph, ti, du, st = "Size 2", "e[1,2]: try both roots", 3.2, True
        else:
            cap = (f"All {n} words: each root reuses two finished subtrees from the table. Best root "
                   f"<b>{words[r - 1]}</b>, e[1,{n}] = <b>{t}</b>, i.e. <b>{per_lookup(t, total)}</b> comparisons per lookup.")
            ph, ti, du, st = f"Size {n}", f"e[1,{n}]: the whole dictionary", 3.6, True
        s.step(cap, phase=ph, title=ti, dur=du, still=st)
    elif last:
        reset()
        s.remove(*panel)
        panel.clear()
        for a in range(1, n - l + 2):
            s.set(cell(a, a + l - 1), style="chosen")
        if l == 1:
            cap = "The other single keys: each cell is its own weight plus both neighbouring misses, counted twice."
        else:
            cap = (f"Size {l}: each range tries all {l} roots, combining two smaller ranges that are already final. "
                   f"The small line records the winning root.")
        s.step(cap, phase=f"Size {l}", title=f"Fill the size-{l} diagonal", dur=2.6)
    tries.clear()


e, w, root = optimal_bst(p, q, cnt, on_step=hook)
tree = construct_optimal_bst(root, 1, n)
reset()
s.remove(*panel)
for i in range(1, n + 2):
    for j in range(i - 1, n + 1):
        s.set(cell(i, j), style="muted" if j == i - 1 else "default")

# ------------------------------------------------------------------ CONSTRUCT-OPTIMAL-BST
children, levels = {}, {}


def walk(t, depth):
    if isinstance(t, int):
        nid = f"t_d{t}"
        levels[nid] = depth
        return nid
    r, left, right = t
    nid = f"t_k{r}"
    levels[nid] = depth
    children[nid] = [walk(left, depth + 1), walk(right, depth + 1)]
    return nid


top = walk(tree, 0)
pos = tree_layout(top, children, y0=226, dy=88, x_left=PX, x_right=1250)
parent = {c: v for v, cs in children.items() for c in cs}


def add(nid):
    x, y = pos[nid]
    if nid.startswith("t_k"):
        k = int(nid[3:])
        s.node(nid, x, y, words[k - 1], r=31, style="chosen")
    else:
        s.node(nid, x, y, nid[2:], r=17, style="muted")
    if nid in parent:
        s.edge("e" + nid, parent[nid], nid)


def range_of(nid):
    """Key range i..j of a key node in the tree (in-order over its subtree)."""
    keys = []

    def go(v):
        if v.startswith("t_k"):
            go(children[v][0]); keys.append(int(v[3:])); go(children[v][1])
    go(nid)
    return keys[0], keys[-1]


groups = [[v for v in levels if levels[v] == 0], [v for v in levels if levels[v] == 1],
          [v for v in levels if levels[v] >= 2]]
for g, group in enumerate(groups):
    for v in [x for x in levels if x.startswith("t_k")]:
        if v in s.el:
            s.set(v, style="default")
    for v in group:
        add(v)
        if v.startswith("t_k"):
            i, j = range_of(v)
            s.set(cell(i, j), style="active")
    if g == 0:
        r = root[1][n]
        cap = (f"CONSTRUCT-OPTIMAL-BST: root[1,{n}] = {r}, so <b>{words[r - 1]}</b> is the root. "
               f"Keys before it form the left subtree, keys after it the right.")
    elif g == 1:
        names = [words[int(v[3:]) - 1] for v in group if v.startswith("t_k")]
        cap = (f"Recurse into each side: root[1,{root[1][n] - 1}] and root[{root[1][n] + 1},{n}] give "
               f"<b>{' and '.join(names)}</b>.")
    else:
        cap = ("The last keys and the miss leaves d0…d5 complete the tree. Every leaf is a 'not in dictionary' "
               "answer between two neighbouring words.")
    s.step(cap, phase="Build tree", title="Rebuild the tree from root[ ]", dur=2.8)
    for v in group:
        if v.startswith("t_k"):
            i, j = range_of(v)
            s.set(cell(i, j), style="blue")

for v in levels:
    if v.startswith("t_k"):
        s.set(v, style="done")
s.set(cell(1, n), style="done")
mid = tree_cost(middle_tree(1, n), p, q)
s.count(size=n, checks=cnt.checks)
s.step(f"Optimal tree: <b>{per_lookup(e[1][n], total)}</b> comparisons per lookup on average, versus "
       f"{per_lookup(mid, total)} for the tree rooted at the middle word <i>{words[(1 + n) // 2 - 1]}</i>, found with "
       f"{cnt.checks} root checks. Frequencies, not alphabetical position, decide the shape.",
       phase="Done", title="The optimal lookup tree", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
