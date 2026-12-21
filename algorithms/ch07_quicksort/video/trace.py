"""Animation trace for quicksort (Lomuto partition), driven by the real implementation's hook.
The first PARTITION is shown comparison by comparison; later ones are summarised."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from quicksort import Stats, load, quicksort  # noqa: E402

items = load(HERE.parent / "data" / "products.csv")
n, BW, Y = len(items), 130, 300
price = {k: it.price_rm for k, it in enumerate(items)}
name = {k: it.name for k, it in enumerate(items)}
pos = list(range(n))                      # pos[slot] = product (original index) in that slot
final = set()                             # slots whose item is in its final place
st = Stats()
state = {"detail": True, "parts": 0, "pivot": None}


def x_of(slot):
    return row_x(n, slot, BW)


def span(a, b):
    """x and width of a rect around slots a..b (inclusive)."""
    return x_of(a) - 8, (b - a + 1) * (BW + 12) - 12 + 16


def region(rid, a, b, label):
    if b < a:
        s.hide(rid)
        return
    x, w = span(a, b)
    s.set(rid, x=x, w=w, label=label)
    s.show(rid)


def restyle(p, r):
    for slot, k in enumerate(pos):
        if slot in final:
            s.set(f"c{k}", style="done")
        elif p <= slot <= r:
            s.set(f"c{k}", style="default")
        else:
            s.set(f"c{k}", style="muted")


def move():
    for slot, k in enumerate(pos):
        s.set(f"c{k}", x=x_of(slot))


def counters():
    s.count(comparisons=st.comparisons, swaps=st.swaps, partitions=st.partitions)


s = Scene("Quicksort")
s.rect("range", 0, Y - 40, 10, 150, style="muted")
s.rect("lo", 0, Y - 40, 10, 150, style="blue")
s.rect("hi", 0, Y - 40, 10, 150, style="muted")
s.hide("range", "lo", "hi")
for slot, k in enumerate(pos):
    s.box(f"c{k}", x_of(slot), Y, f"RM{price[k]}", sub=name[k], w=BW, h=74)
    s.label(f"ix{slot}", x_of(slot) + BW / 2, Y + 128, f"A[{slot}]", size=13, anchor="middle")
s.step("A shopper taps <b>Sort by price: low to high</b> on a page of 8 phone accessories. "
       "The server sorts the page's array in place before sending it back.",
       phase="Problem", title="Sort a shop page by price", dur=3.2, still=True)


def hook(event, p, r, i, j, *extra):
    if event == "partition":
        state["parts"] += 1
        state["pivot"] = pos[r]
        x = price[pos[r]]
        restyle(p, r)
        s.set(f"c{pos[r]}", style="red")
        s.pointer("pv", f"c{pos[r]}", "pivot", side="bottom", style="red")
        counters()
        if state["detail"]:
            s.hide("range")
            region("lo", p, i, f"≤ RM{x}")
            region("hi", p, -1, "")
            s.step(f"PARTITION picks the last item, <b>{name[pos[r]]} RM{x}</b>, as the pivot. "
                   f"Cheaper items will go to its left, dearer ones to its right.",
                   phase="Partition 1", title=f"PARTITION A[{p}..{r}] around RM{x}", dur=2.8)
        else:
            region("range", p, r, f"A[{p}..{r}]")
            s.step(f"Recurse on A[{p}..{r}]: pivot <b>RM{x}</b> ({name[pos[r]]}).",
                   phase=f"Partition {state['parts']}", title=f"PARTITION A[{p}..{r}] around RM{x}", dur=1.8)
    elif event == "compare" and state["detail"]:
        small = extra[0]
        k = pos[j]
        x = price[state["pivot"]]
        s.set(f"c{k}", style="active")
        s.pointer("pj", f"c{k}", "j", side="top")
        counters()
        if small:
            cap = f"j finds <b>RM{price[k]}</b> ≤ RM{x}: it belongs on the cheap side, so grow that side by one."
        else:
            cap = f"RM{price[k]} &gt; RM{x}: leave it; the dear side simply grows as j moves on."
        s.step(cap, dur=1.5)
        if not small:
            s.set(f"c{k}", style="default")
            region("hi", i + 1, j, f"&gt; RM{x}".replace("&gt;", ">"))
    elif event == "swap":
        pos[i], pos[j] = pos[j], pos[i]
        if state["detail"]:
            move()
            x = price[state["pivot"]]
            s.set(f"c{pos[i]}", style="chosen")
            region("lo", p, i, f"≤ RM{x}")
            region("hi", i + 1, j, f"> RM{x}")
            counters()
            s.step(f"Exchange A[{i}] and A[{j}]: {name[pos[i]]} joins the cheap side.", dur=1.4)
            s.set(f"c{pos[i]}", style="default")
    elif event == "pivot":
        pos[i], pos[j] = pos[j], pos[i]
        final.add(i)
        move()
        restyle(p, r)
        x = price[pos[i]]
        counters()
        if state["detail"]:
            region("lo", p, i - 1, f"≤ RM{x}")
            region("hi", i + 1, r, f"> RM{x}")
            s.remove("pj")
            s.step(f"Swap the pivot into slot {i}: <b>RM{x} is now in its final place</b>. "
                   f"{i - p} cheaper items on the left, {r - i} dearer on the right; sort each side recursively.",
                   phase="Pivot placed", dur=3.2, still=True)
            s.hide("lo", "hi")
            state["detail"] = False
        else:
            s.step(f"RM{x} lands in slot {i}. " + (
                "Every other item was cheaper: a lopsided split, the cause of quicksort's Θ(n²) worst case."
                if i == r and r - p >= 2 else f"Left part: {i - p} item(s), right part: {r - i}."),
                dur=2.2, still=(state["parts"] == 2))
        s.remove("pv")
    elif event == "single":
        final.add(p)


quicksort(items, key=lambda it: it.price_rm, stats=st, on_step=hook)
s.hide("range")
for k in pos:
    s.set(f"c{k}", style="done")
counters()
s.step(f"Sorted low to high: USB-C cable RM19 first, Smartwatch RM159 last. <b>{st.comparisons} comparisons, "
       f"{st.partitions} partitions</b>, {st.swaps} exchanges (counting CLRS's exchanges of an item with itself).",
       phase="Done", title="Page sorted by price", dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
