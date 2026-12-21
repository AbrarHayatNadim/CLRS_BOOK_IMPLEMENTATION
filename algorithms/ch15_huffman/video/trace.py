"""Animation trace for Huffman codes, driven by the real implementation's hook.
The min-priority queue is drawn as a forest (as in CLRS Figure 15.5): trees left to right in queue
order, roots aligned on top. Each merge joins the two leftmost trees under a new node."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, tree_layout  # noqa: E402
from huffman import Node, codes, cost, fixed_bits, huffman, load  # noqa: E402

rows = load(HERE.parent / "data" / "gateway_status.csv")
C = [(sym, cnt) for sym, _, cnt in rows]
status = {sym: st for sym, st, _ in rows}
n = len(C)
Y0, DY, XL, XR, R = 146, 64, 50, 1230, 27
SLOT = (XR - XL) / n


def nid(v: Node) -> str:
    return f"n{v.seq}"


def leaves(v):
    return 1 if v.symbol is not None else leaves(v.left) + leaves(v.right)


def place(queue):
    """Lay out the forest: each tree gets width proportional to its leaf count."""
    x = XL
    for t in queue:
        kids = {}

        def walk(v):
            if v.symbol is None:
                kids[nid(v)] = [nid(v.left), nid(v.right)]
                walk(v.left)
                walk(v.right)
        walk(t)
        w = leaves(t) * SLOT
        for k, (px, py) in tree_layout(nid(t), kids, y0=Y0, dy=DY, x_left=x, x_right=x + w).items():
            s.set(k, x=px, y=py)
        x += w


s = Scene("Huffman codes")
for k, (sym, cnt) in enumerate(C):
    s.node(f"n{k}", XL + SLOT * (k + 0.5), Y0, sym, sub=f"{status[sym]} {cnt}", r=R)
    s.label(f"fx{k}", XL + SLOT * (k + 0.5), Y0 + R + 40, format(k, "03b"), size=17, anchor="middle", style="muted", weight=800)
s.label("fxl", 640, Y0 + 130, "fixed-length code: 3 bits for every status, however common", size=16, anchor="middle",
        style="muted", weight=700)
s.label("ql", XL, 106, "min-priority queue Q  (smallest frequency on the left)", size=14, style="muted", weight=700)
s.hide("ql")
s.count(merges=0, bits=0)
s.step("A payment gateway logs a status for every message: 100 messages, 7 statuses. A fixed-length code needs "
       "<b>3 bits each = 300 bits</b>. Common statuses deserve shorter codes.",
       phase="Problem", title="Compress a payment gateway's status log", dur=3.8, still=True)
st = {"merges": 0, "bits": 0, "queue": []}
# initial queue order = (frequency, input position)
init = sorted(range(n), key=lambda k: (C[k][1], k))
for slot, k in enumerate(init):
    s.set(f"n{k}", x=XL + SLOT * (slot + 0.5))
s.show("ql")
s.remove(*[f"fx{k}" for k in range(n)], "fxl")
s.step("HUFFMAN puts all 7 statuses in a <i>min-priority queue</i> keyed on frequency. Ties are broken by a "
       "sequence number (input order, then creation order), so Python and Java build the same tree.",
       phase="Plan", title="Every status starts as its own tree", dur=3.6)


def hook(event, nodes, queue):
    if event == "extract":
        x, y = nodes
        s.set(nid(x), style="active")
        s.set(nid(y), style="active")
        tie = (f" Frequencies tie at {x.freq}: the smaller sequence number, "
               f"{'status ' + x.symbol if x.symbol else 'the older tree'}, comes out first and goes left.") if x.freq == y.freq else ""
        s.step(f"EXTRACT-MIN twice: the two rarest trees, <b>{x.freq}</b> and <b>{y.freq}</b>.{tie}",
               phase=f"Merge {st['merges'] + 1}", title="Join the two least frequent trees", dur=2.4 if not tie else 3.6,
               still=bool(tie))
    else:
        (z,) = nodes
        st["merges"] += 1
        st["bits"] += z.freq
        s.node(nid(z), 0, Y0, str(z.freq), r=R, style="chosen")
        s.edge(f"e{z.left.seq}", nid(z), nid(z.left), label="0")
        s.edge(f"e{z.right.seq}", nid(z), nid(z.right), label="1")
        s.set(nid(z.left), style="default")
        s.set(nid(z.right), style="default")
        place(queue)
        s.count(merges=st["merges"], bits=st["bits"])
        s.step(f"New node z = {z.left.freq} + {z.right.freq} = <b>{z.freq}</b>, left child bit 0, right child bit 1; INSERT it. "
               f"Everything under z gets one more bit: +{z.freq} bits.",
               phase=f"Merge {st['merges']}", dur=2.6, still=(st["merges"] == 2))
        s.set(nid(z), style="default")


root = huffman(C, on_step=hook)
table = codes(root)
B, FX = cost(C, table), fixed_bits(C)
assert B == st["bits"]
leaf_seq = {sym: k for k, (sym, _) in enumerate(C)}
for sym, code in table.items():
    k = leaf_seq[sym]
    s.set(f"n{k}", style="done")
    s.label(f"c{k}", s.el[f"n{k}"]["x"], s.el[f"n{k}"]["y"] + R + 40, code, size=17, anchor="middle", style="red", weight=800)
s.hide("ql")
s.step("Read each code from the root: left = 0, right = 1. <i>approved</i> (52 of 100) gets the 1-bit code <b>1</b>; "
       "rare <i>chargeback</i> and <i>fraud hold</i> get 5 bits. No code is a prefix of another.",
       phase="Codes", title="Read the code words", dur=4.0)
s.step(f"Done: the log needs <b>{B} bits instead of {FX}</b>, saving {100 * (FX - B) / FX:.1f}%. "
       "Brute force over every merge order confirms no prefix code does better.",
       phase="Done", title=f"{B} bits instead of {FX}", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
