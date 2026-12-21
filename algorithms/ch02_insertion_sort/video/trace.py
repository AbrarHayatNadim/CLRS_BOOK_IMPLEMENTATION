"""Animation trace for insertion sort, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from insertion_sort import Stats, insertion_sort, load  # noqa: E402

quotes = load(HERE.parent / "data" / "watchlist.csv")
n, W, Y = len(quotes), 140, 300
s = Scene("Insertion sort")
ids = [q.ticker for q in quotes]                 # element id = ticker
pos = list(ids)                                  # which ticker sits in each slot (mirrors A)
for i, q in enumerate(quotes):
    s.box(q.ticker, row_x(n, i, W), Y, f"{q.change_pct:+.1f}%", sub=q.ticker, w=W, h=74)
s.step("A trader's watch list arrives in feed order. The goal: rank by today's change, <b>best first</b>.",
       phase="Problem", title="Rank the watch list by price change", dur=3.2, still=True)
s.box("sorted", 0, 0, "")  # placeholder replaced by a rect below
s.remove("sorted")
s.rect("prefix", row_x(n, 0, W) - 10, Y - 40, W + 20, 150, style="blue", label="sorted")
s.step("Insertion sort grows a <i>sorted prefix</i> on the left. One item on its own is already sorted.",
       phase="Plan", title="Grow a sorted prefix, one item at a time", dur=2.8)

st = Stats()
state = {"key": None}


def hook(event, i, j):
    if event == "pick":
        tk = pos[i]
        state["key"] = tk
        s.set(tk, style="active", y=Y - 110)
        s.pointer("kp", tk, "key")
        s.count(comparisons=st.comparisons, shifts=st.shifts)
        s.step(f"Take <b>{tk}</b> ({s.el[tk]['text']}) as the key. Compare it with the sorted items to its left.",
               phase=f"Insert item {i + 1}", title=f"Insert {tk} into the sorted prefix", dur=1.6, still=(i == 3))
    elif event == "shift":
        moved = pos[j]
        pos[j + 1] = moved
        s.set(moved, x=row_x(n, j + 1, W), style="chosen")
        s.count(comparisons=st.comparisons, shifts=st.shifts)
        s.step(f"{s.el[state['key']]['text']} beats {moved} ({s.el[moved]['text']}): shift {moved} one place right.", dur=1.2)
        s.set(moved, style="default")
    elif event == "insert":
        tk = state["key"]
        pos[j] = tk
        s.set(tk, x=row_x(n, j, W), y=Y, style="done")
        s.remove("kp")
        s.set("prefix", w=(i + 1) * (W + 12) - 12 + 20)
        s.count(comparisons=st.comparisons, shifts=st.shifts)
        s.step(f"Drop <b>{tk}</b> into slot {j + 1}. The sorted prefix now holds {i + 1} of {n} items.", dur=1.5,
               still=(i == n - 1))
        s.set(tk, style="default")


insertion_sort(quotes, key=lambda q: q.change_pct, reverse=True, stats=st, on_step=hook)
for t in ids:
    s.set(t, style="done")
s.set("prefix", style="done", label="ranked")
s.count(comparisons=st.comparisons, shifts=st.shifts)
s.step(f"Ranked: AXIATA leads at +2.6%, GENTING trails at &minus;1.5%. <b>{st.comparisons} comparisons, {st.shifts} shifts</b>: "
       f"each shift fixes exactly one out-of-order pair.", phase="Done", title="Watch list ranked", dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
