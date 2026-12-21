"""Animation trace for the heap-based max-priority queue, driven by the real implementation's hooks.
Left: the waiting room as a heap (tree + array). Right: patients served, in order."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from priority_queue import load, parent, run  # noqa: E402

ops = load(HERE.parent / "data" / "er_triage.csv")
complaint = {}
BW, AY, CX = 140, 452, 450               # array box width, array y, centre x of the heap area
SX, SW = 960, 250                        # served column
state = {"pq": None, "op": None, "served": 0, "edges": set(), "swapped": False}


def tree_xy(i):
    d = (i + 1).bit_length() - 1
    k = i - (2 ** d - 1)
    span = 720
    return CX - span / 2 + (k + 0.5) * span / 2 ** d, 130 + d * 100


def arr_x(i):
    return row_x(5, i, BW, x0=CX - (5 * BW + 4 * 12) / 2)


def place():
    A = state["pq"].A
    for slot, (k, p) in enumerate(A):
        x, y = tree_xy(slot)
        s.set(f"n_{p}", x=x, y=y)
        s.set(f"b_{p}", x=arr_x(slot), y=AY)
    for c in range(1, 5):
        if c < len(A):
            a, b = f"n_{A[parent(c)][1]}", f"n_{A[c][1]}"
            if c in state["edges"]:
                s.set(f"e{c}", a=a, b=b)
                s.show(f"e{c}")
            else:
                s.edge(f"e{c}", a, b)
                state["edges"].add(c)
        elif c in state["edges"]:
            s.hide(f"e{c}")
    for slot in range(5):
        if slot < len(A):
            s.show(f"ix{slot}")
        else:
            s.hide(f"ix{slot}")


def paint(p, style):
    s.set(f"n_{p}", style=style)
    s.set(f"b_{p}", style=style)


def plain():
    for _, p in state["pq"].A:
        paint(p, "default")


def counters():
    pq = state["pq"]
    s.count(comparisons=pq.stats.comparisons, swaps=pq.stats.swaps, waiting=len(pq))


s = Scene("Priority queue (binary max-heap)")
s.label("lt", 60, 110, "waiting room: max-heap", size=14, style="muted", weight=700)
s.label("ls", SX, 110, "served, in order", size=14, style="muted", weight=700)
for slot in range(5):
    s.label(f"ix{slot}", arr_x(slot) + BW / 2, AY + 86, f"A[{slot}]", size=13, anchor="middle")
s.hide(*[f"ix{i}" for i in range(5)])
s.rect("col", SX - 14, 124, SW + 28, 4 * 66 + 22, style="muted")
s.step("An emergency department must always see the <b>most urgent</b> patient next, while new patients keep "
       "arriving and a waiting patient can suddenly get worse.",
       phase="Problem", title="Triage queue in an emergency department", dur=3.2, still=True)


def on_op(when, op, pq, served):
    state["pq"], state["op"] = pq, op
    if op.complaint:
        complaint[op.patient] = op.complaint


def hook(event, i, j):
    pq, op = state["pq"], state["op"]
    if event == "insert":
        p = op.patient
        x, y = tree_xy(i)
        s.node(f"n_{p}", x, y, str(op.priority), sub=p, r=28, style="active")
        s.box(f"b_{p}", arr_x(i), AY, str(op.priority), sub=f"{p} {complaint[p]}", w=BW, h=64, style="active")
        state["swapped"] = False
        place()
        counters()
        first = len(pq) == 1
        s.step(f"<b>{p}</b> arrives ({complaint[p]}, urgency {op.priority}). MAX-HEAP-INSERT puts it in the next free "
               f"slot, A[{i}]{', the root' if first else ''}, then lets it rise past less urgent parents.",
               phase=f"Insert {p}", title="MAX-HEAP-INSERT", dur=2.2 if len(pq) < 3 else 1.8)
    elif event == "increase" and op.op == "INCREASE":
        p = op.patient
        old = s.el[f"n_{p}"]["text"]
        s.set(f"n_{p}", text=str(int(j)), style="red")
        s.set(f"b_{p}", text=str(int(j)), sub=f"{p} {complaint[p]}", style="red")
        state["swapped"] = False
        counters()
        s.step(f"<b>{p}</b> goes into anaphylaxis: urgency {old} &rarr; <b>{int(j)}</b>. The handle map finds P3's slot "
               f"A[{i}] in O(1); now it must bubble up.", phase="Increase key", title="MAX-HEAP-INCREASE-KEY",
               dur=2.8, still=True)
    elif event == "swap":
        child, par = pq.A[i][1], pq.A[j][1]
        place()
        counters()
        state["swapped"] = True
        if op.op == "EXTRACT":
            paint(par, "active")
            s.step(f"Sift down: {par} ({int(pq.A[j][0])}) is less urgent than its child {child} "
                   f"({int(pq.A[i][0])}), so they swap.", dur=1.6)
            paint(par, "default")
        else:
            s.step(f"{par} ({int(pq.A[j][0])}) is more urgent than its parent {child} ({int(pq.A[i][0])}): swap them.",
                   dur=1.6)
    elif event == "settled":
        plain()
    elif event == "extract":
        top_k, top = i
        state["served"] += 1
        k = state["served"]
        s.remove(f"n_{top}")
        s.set(f"b_{top}", x=SX, y=134 + (k - 1) * 66, w=SW, h=56, style="done",
              text=f"{k}. {top} ({int(top_k)})", sub=complaint[top])
        place()
        if len(pq):
            paint(pq.A[0][1], "active")
        counters()
        s.step(f"Doctor free: MAX-HEAP-EXTRACT-MAX serves <b>{top}</b> (urgency {int(top_k)}) from the root. "
               f"The last patient moves to the root and sinks to restore the heap.",
               phase=f"Serve #{k}", title="MAX-HEAP-EXTRACT-MAX", dur=2.4, still=(k == 1))
        plain()


served, pq = run(ops, on_step=hook, on_op=on_op)
plain()
for _, p in pq.A:
    s.set(f"n_{p}", style="blue")
    s.set(f"b_{p}", style="blue")
counters()
order = ", ".join(f"{p}" for _, p in served)
s.step(f"Served in triage order <b>{order}</b>; P6, P1 and P7 still wait, P6 next. "
       f"<b>{pq.stats.comparisons} comparisons, {pq.stats.swaps} swaps</b>: each operation costs O(lg n).",
       phase="Done", title="Every patient seen in order of urgency", dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
