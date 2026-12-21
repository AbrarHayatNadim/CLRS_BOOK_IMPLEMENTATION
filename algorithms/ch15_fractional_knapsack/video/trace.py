"""Animation trace for the fractional knapsack, driven by the real implementation's hook.
Commodity cards (top) are sorted by value per tonne; loads fill the barge deck (bottom) to scale."""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from fractional_knapsack import CAPACITY, by_density, fractional_knapsack, load  # noqa: E402

items = load(HERE.parent / "data" / "barge_cargo.csv")
n, CW, CY = len(items), 170, 130
HX, HY, PXT = 140, 370, 1000 / CAPACITY        # deck: 1000 px for 50 t


def fmt(x):
    return f"{float(x):g}"


s = Scene("Fractional knapsack")
for i, it in enumerate(items):
    s.box(f"c{i}", row_x(n, i, CW), CY, it.name, sub=f"{it.weight} t · RM {it.value}k", w=CW, h=84)
s.rect("hold", HX - 14, HY - 34, 1000 + 28, 150, style="blue", label=f"Barge deck: {CAPACITY} t limit")
for k in range(0, CAPACITY + 1, 10):
    s.label(f"sc{k}", HX + k * PXT, HY + 140, f"{k} t", size=13, anchor="middle", style="muted", weight=700)
s.count(loaded_t=0, value_RMk=0)
s.step(f"A barge from Port Klang to Kuching can carry <b>{CAPACITY} tonnes</b>. Six bulk commodities are on offer, "
       "and any part of a lot can be loaded. Which mix earns the most?",
       phase="Problem", title="Load a barge with the most valuable cargo", dur=4.2, still=True)

for i, it in enumerate(items):
    s.label(f"d{i}", row_x(n, i, CW) + CW / 2, CY + 112, f"RM {it.value / it.weight:.1f}k / t", size=17,
            anchor="middle", style="blue", weight=800)
s.step("Key quantity: <b>value per tonne</b>. Cocoa beans earn RM 12.0k for every tonne of deck space; "
       "urea earns only RM 2.0k.", phase="Density", title="Value per tonne of each lot", dur=3.6)

order = by_density(items)
for slot, i in enumerate(order):
    s.set(f"c{i}", x=row_x(n, slot, CW))
    s.set(f"d{i}", x=row_x(n, slot, CW) + CW / 2)
s.step("Sort the lots by value per tonne, best first (O(n lg n)). The greedy rule: fill the deck with the "
       "densest cargo, then the next, until it is full.", phase="Sort", title="Densest cargo first", dur=3.8, still=True)

state = {"loaded": Fraction(0), "value": Fraction(0), "steps": 0}


def hook(event, i, amount, room):
    it = items[i]
    if event == "skip":
        s.set(f"c{i}", style="muted")
        s.set(f"d{i}", style="muted")
        s.step(f"The deck is full, so <b>{it.name}</b> stays on the quay.", phase="Full", title="Deck full", dur=2.2)
        return
    v = Fraction(it.value) * amount / it.weight
    x = HX + float(state["loaded"]) * PXT
    state["loaded"] += amount
    state["value"] += v
    state["steps"] += 1
    short = it.name.replace(" fertiliser", "").replace("Crude palm oil", "Palm oil")
    s.set(f"c{i}", style="chosen" if event == "part" else "done")
    s.box(f"h{i}", x, HY, short, sub=f"{fmt(amount)} t · RM {fmt(v)}k", w=float(amount) * PXT, h=80,
          style="chosen" if event == "part" else "done")
    s.count(loaded_t=fmt(state["loaded"]), value_RMk=fmt(state["value"]))
    if event == "all":
        cap = (f"All <b>{it.weight} t of {it.name}</b> fits: +RM {fmt(v)}k. "
               f"{fmt(room)} t of deck space left.")
    else:
        s.set(f"c{i}", sub=f"{fmt(amount)} of {it.weight} t loaded")
        cap = (f"Only {fmt(amount)} t of the {it.weight} t of <b>{it.name}</b> fits. Take that fraction: "
               f"{fmt(amount)}/{it.weight} of RM {it.value}k = <b>RM {fmt(v)}k</b>. The deck is now full.")
    s.step(cap, phase="Load", title=f"Load {it.name}", dur=3.6, still=(event == "part"))


total, take = fractional_knapsack(items, CAPACITY, on_step=hook)

best01 = [0] * (CAPACITY + 1)                     # 0-1 comparison: lots cannot be split
for it in items:
    for c in range(CAPACITY, it.weight - 1, -1):
        best01[c] = max(best01[c], best01[c - it.weight] + it.value)
s.step(f"Why splitting matters: if every lot had to go whole (0-1 knapsack), the best load would earn only "
       f"<b>RM {best01[CAPACITY]}k</b>, and greedy-by-density is not optimal there.",
       phase="Compare", title="Fractional versus whole lots", dur=4.2)
s.step(f"Done: cocoa, palm oil, diesel and 10 t of rice fill all {CAPACITY} t for <b>RM {fmt(total)}k</b>, "
       "the maximum possible. Only the last lot loaded is ever split.",
       phase="Done", title=f"Best cargo: RM {fmt(total)}k", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
