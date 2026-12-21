"""Animation trace for heapsort, driven by the real implementation's hook.
The heap is drawn twice: as a binary tree (top) and as the array it lives in (bottom)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from heapsort import Stats, heapsort, left, load, parent, right  # noqa: E402

readings = load(HERE.parent / "data" / "fridge_log.csv")
n, BW, AY = len(readings), 110, 452
temp = {k: r.temp_c for k, r in enumerate(readings)}
time = {k: r.time for k, r in enumerate(readings)}
pos = list(range(n))                       # pos[slot] = reading (by original index) now in that slot
state = {"size": n, "fast": False, "dirty": False, "extracts": 0}


def tree_xy(i):
    """Classic heap drawing: level d holds slots 2^d-1 .. 2^(d+1)-2, spread evenly."""
    d = (i + 1).bit_length() - 1
    k = i - (2 ** d - 1)
    span = 960
    return 640 - span / 2 + (k + 0.5) * span / 2 ** d, 118 + d * 74


def place():
    for slot, k in enumerate(pos):
        x, y = tree_xy(slot)
        s.set(f"n{k}", x=x, y=y)
        s.set(f"b{k}", x=row_x(n, slot, BW))
    for c in range(1, n):
        s.set(f"e{c}", a=f"n{pos[parent(c)]}", b=f"n{pos[c]}")
        if c >= state["size"]:
            s.hide(f"e{c}")
        else:
            s.show(f"e{c}")


def reset_styles():
    for slot, k in enumerate(pos):
        st = "done" if slot >= state["size"] else "default"
        s.set(f"n{k}", style=st)
        s.set(f"b{k}", style=st)


def paint(slot, style):
    s.set(f"n{pos[slot]}", style=style)
    s.set(f"b{pos[slot]}", style=style)


def heap_rect():
    sz = state["size"]
    if sz:
        s.set("heap", w=sz * (BW + 12) - 12 + 20, label=f"heap: size {sz}")
    else:
        s.hide("heap")


s = Scene("Heapsort")
s.rect("heap", row_x(n, 0, BW) - 10, AY - 34, n * (BW + 12) - 12 + 20, 128, style="blue", label=f"heap: size {n}")
for slot, k in enumerate(pos):
    x, y = tree_xy(slot)
    s.node(f"n{k}", x, y, f"{temp[k]:.1f}")
    s.box(f"b{k}", row_x(n, slot, BW), AY, f"{temp[k]:.1f}", sub=time[k], w=BW, h=64)
    s.label(f"ix{slot}", row_x(n, slot, BW) + BW / 2, AY + 84, f"A[{slot}]", size=13, anchor="middle")
for c in range(1, n):
    s.edge(f"e{c}", f"n{pos[parent(c)]}", f"n{pos[c]}")
s.label("lt", 40, 124, "tree view", size=14, style="muted", weight=700)
s.label("la", 40, AY + 38, "array", size=14, style="muted", weight=700)
s.hide(*[f"n{k}" for k in range(n)], *[f"e{c}" for c in range(1, n)], "lt", "heap")
s.step("A cold-chain logger holds 8 hourly fridge temperatures (°C). It must sort them <b>in place</b>, "
       "with no spare memory, to report min, median, max and excursions above 8 °C.",
       phase="Problem", title="Sort a vaccine fridge's temperature log in place", dur=3.4, still=True)
s.show(*[f"n{k}" for k in range(n)], *[f"e{c}" for c in range(1, n)], "lt", "heap")
s.step("Heapsort reads the same array as a binary tree: slot i has children 2i+1 and 2i+2. "
       "Nothing is copied; the tree is just a way of looking at A.",
       phase="Plan", title="The array is a binary tree", dur=3.2)

st = Stats()


def hook(event, i, j, size):
    s.count(comparisons=st.comparisons, swaps=st.swaps)
    if event == "build":
        return
    if event == "compare":
        if state["fast"]:
            return
        kids = [c for c in (left(i), right(i)) if c < size]
        paint(i, "active")
        for c in kids:
            paint(c, "blue")
        if j != i:
            paint(j, "chosen")
        a = f"{temp[pos[i]]:.1f}"
        if j == i:
            cap = f"Heapify slot {i}: <b>{a}</b> is already at least as large as its children, so this subtree is a heap."
        else:
            cap = f"Heapify slot {i}: the larger child <b>{temp[pos[j]]:.1f}</b> beats {a}, so they must swap."
        ph = "Build max-heap" if state["extracts"] == 0 else f"Extract {state['extracts']}"
        s.step(cap, phase=ph, dur=1.6)
        reset_styles()
    elif event == "swap":
        pos[i], pos[j] = pos[j], pos[i]
        place()
        if state["fast"]:
            state["dirty"] = True
            return
        paint(j, "chosen")
        s.step(f"Swap: {temp[pos[i]]:.1f} rises to slot {i}, {temp[pos[j]]:.1f} sinks to slot {j} and keeps sinking if needed.",
               dur=1.4)
        reset_styles()
    elif event == "built":
        paint(0, "chosen")
        s.step("Max-heap built: every parent is at least as warm as its children, so the hottest reading, "
               f"<b>{temp[pos[0]]:.1f} °C</b>, sits at the root A[0].",
               phase="Heap ready", title="BUILD-MAX-HEAP done", dur=3.0, still=True)
        reset_styles()
    elif event == "extract":
        state["extracts"] += 1
        if state["fast"] and state["dirty"]:
            reset_styles()
            paint(0, "chosen")
            s.step(f"Heap restored: next maximum <b>{temp[pos[0]]:.1f}</b> is at the root.", dur=1.2)
            reset_styles()
        state["dirty"] = False
        if state["extracts"] == 3:
            state["fast"] = True
        top = pos[0]
        pos[0], pos[j] = pos[j], pos[0]
        state["size"] = size
        place()
        reset_styles()
        heap_rect()
        if j > 0:
            paint(0, "active")
        s.set(f"n{top}", style="done")
        s.set(f"b{top}", style="done")
        if state["fast"]:
            cap = f"Move max <b>{temp[top]:.1f}</b> to slot {j}; the heap shrinks to {size}."
            s.step(cap, phase=f"Extract {state['extracts']}", title="Repeat: extract the max, re-heapify",
                   dur=1.3)
        else:
            cap = (f"Swap the root <b>{temp[top]:.1f}</b> into slot {j}: that is its final place. The heap shrinks to "
                   f"{size}, and the new root {temp[pos[0]]:.1f} is probably too small.")
            s.step(cap, phase=f"Extract {state['extracts']}", title="Extract the max, then MAX-HEAPIFY the root",
                   dur=2.6, still=(state["extracts"] == 1))
        reset_styles()
    elif event == "sorted":
        state["size"] = 0
        place()
        heap_rect()


heapsort(readings, key=lambda r: r.temp_c, stats=st, on_step=hook)
for k in range(n):
    s.set(f"b{k}", style="done")
    s.set(f"n{k}", style="done")
s.set(f"b{pos[-1]}", style="red")
s.set(f"n{pos[-1]}", style="red")
s.count(comparisons=st.comparisons, swaps=st.swaps)
s.step(f"Sorted in place: min 2.8, median 4.9, max <b>8.3 °C</b>, the one excursion (08:00, red). "
       f"<b>{st.comparisons} comparisons, {st.swaps} swaps</b>, never more than O(n lg n).",
       phase="Done", title="Fridge log sorted", dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
