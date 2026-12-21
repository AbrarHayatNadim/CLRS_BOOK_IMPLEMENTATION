"""Animation trace for offline caching, driven by the real implementation's hooks.
Top: the recorded request trace with a hit/miss row per policy. Bottom: the 3 cache slots of
furthest-in-future (left, labelled with each block's next request) and LRU (right, last request)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from offline_caching import CACHE_SLOTS, furthest_in_future, load, lru  # noqa: E402

req = load(HERE.parent / "data" / "fx_requests.csv")
n, k = len(req), CACHE_SLOTS
RW, RY = 66, 112
SW, SY = 160, 318
PANEL = {"b": 40, "l": 660}


def rx(i):
    return row_x(n, i, RW, gap=8)


def sx(p, j):
    return PANEL[p] + 34 + j * (SW + 16)


ev = {"b": [], "l": []}
fb = furthest_in_future(req, k, on_step=lambda *a: ev["b"].append(a))
fl = lru(req, k, on_step=lambda *a: ev["l"].append(a))


def next_req(b, i):
    """Next request for block b at position >= i, 1-based for display."""
    for t in range(i, n):
        if req[t] == b:
            return f"next: #{t + 1}"
    return "never again"


def last_req(b, i):
    for t in range(i, -1, -1):
        if req[t] == b:
            return f"last: #{t + 1}"
    return ""


s = Scene("Offline caching")
for i, b in enumerate(req):
    s.box(f"r{i}", rx(i), RY, b, sub=f"#{i + 1}", w=RW, h=52)
s.label("lb", 20, RY + 87, "Belady", size=13, style="blue", weight=800)
s.label("ll", 20, RY + 117, "LRU", size=13, style="muted", weight=800)
s.rect("pb", PANEL["b"], SY - 56, 580, 236, style="blue", label="Furthest in future (Belady): knows the whole trace")
s.rect("pl", PANEL["l"], SY - 56, 580, 236, style="muted", label="LRU: evicts the least recently used")
for p in "bl":
    for j in range(k):
        s.box(f"{p}s{j}", sx(p, j), SY, "empty", w=SW, h=76, style="muted")
        s.label(f"{p}n{j}", sx(p, j) + SW / 2, SY + 104, "", size=15, anchor="middle", weight=700,
                style="blue" if p == "b" else "muted")
    s.label(f"{p}o", PANEL[p] + 290, SY + 150, "", size=17, anchor="middle", weight=800)
s.count(belady_misses=0, lru_misses=0)
s.step("Yesterday's trace: 14 requests for FX-rate tables hit a bank's mobile API, whose in-memory cache holds "
       "<b>3 tables</b>. Every miss costs a database read. What is the best hit rate any policy could reach?",
       phase="Problem", title="Benchmark an FX-rate cache on a recorded trace", dur=4.0, still=True)

slots = {"b": [None] * k, "l": [None] * k}
miss = {"b": 0, "l": 0}


def paint_labels(i, after):
    """Refresh each slot's label: Belady shows the next request, LRU the last one."""
    for j in range(k):
        bb, lb = slots["b"][j], slots["l"][j]
        s.set(f"bn{j}", text=next_req(bb, i + 1 if after else i) if bb else "")
        s.set(f"ln{j}", text=last_req(lb, i if after else i - 1) if lb else "")


def apply(p, i):
    event, _, j, victim, now = ev[p][i]
    for jj in range(k):
        s.set(f"{p}s{jj}", style="default" if now[jj] else "muted", text=now[jj] or "empty")
    s.set(f"{p}s{j}", style="done" if event == "hit" else "chosen")
    slots[p] = list(now)
    if event != "hit":
        miss[p] += 1
    s.box(f"{p}m{i}", rx(i), RY + (70 if p == "b" else 100), "hit" if event == "hit" else "miss", w=RW, h=24,
          style="done" if event == "hit" else "red")
    s.set(f"{p}o", text="HIT" if event == "hit" else (f"MISS: evict {victim}" if victim else "MISS: load into empty slot"),
          style="done" if event == "hit" else "red")
    return event, victim


decide_stills = {4, 12}
for i, b in enumerate(req):
    for t in range(n):
        s.set(f"r{t}", style="active" if t == i else ("muted" if t < i else "default"))
    eb, el = ev["b"][i][0], ev["l"][i][0]
    if eb == "evict":                                     # show Belady's look-ahead before replacing
        vb, vl = ev["b"][i][3], ev["l"][i][3]
        paint_labels(i, after=False)
        for p, v in (("b", vb), ("l", vl)):
            for j in range(k):
                s.set(f"{p}s{j}", style="red" if slots[p][j] == v and v else ("default" if slots[p][j] else "muted"))
            s.set(f"{p}o", text=f"evict {v}?" if v else "", style="red")
        nb = next_req(vb, i)
        nevers = [x for x in slots["b"] if next_req(x, i) == "never again"]
        why = ("is never requested again" + (f" (so is {', '.join(x for x in nevers if x != vb)}; the tie goes to the lower slot)"
                                             if len(nevers) > 1 else "")) if nb == "never again" else f"is not needed until <b>#{nb.split('#')[1]}</b>, the furthest away"
        lru_part = f"LRU instead evicts <b>{vl}</b>, used longest ago." if vl and vl != vb else (
            "LRU happens to pick the same block." if vl == vb else "LRU still has a hit here.")
        s.step(f"#{i + 1} {b} misses and the cache is full. Belady looks ahead: <b>{vb}</b> {why}. {lru_part}",
               phase=f"Request #{i + 1}", title="Which table should leave the cache?", dur=3.4, still=(i in decide_stills))
    apply("b", i)
    apply("l", i)
    paint_labels(i, after=True)
    s.count(belady_misses=miss["b"], lru_misses=miss["l"])
    if eb == "evict":
        cap = f"Belady swaps {ev['b'][i][3]} out for <b>{b}</b>; LRU " + (
            f"swaps {ev['l'][i][3]} out." if el == "evict" else ("has a hit." if el == "hit" else "fills a slot."))
    elif eb == "fill":
        cap = f"#{i + 1} <b>{b}</b>: the cache still has room, so both policies load it into an empty slot (a compulsory miss)."
    elif el == "hit":
        cap = f"#{i + 1} <b>{b}</b> is in both caches: a hit for each."
    else:
        cap = (f"#{i + 1} <b>{b}</b>: Belady kept it, a hit. LRU evicted it earlier and misses, evicting "
               f"{ev['l'][i][3]}.")
    s.step(cap, phase=f"Request #{i + 1}", title=f"Request #{i + 1}: {b}", dur=2.0 if eb == "evict" else 2.4)

for t in range(n):
    s.set(f"r{t}", style="default")
for p in "bl":
    s.set(f"{p}o", text="")
    for j in range(k):
        s.set(f"{p}s{j}", style="default")
s.step(f"Done: furthest-in-future misses <b>{fb.misses} times (hit rate {100 * fb.hits / n:.0f}%)</b>, the optimum for "
       f"this trace; LRU misses {fl.misses} times ({100 * fl.hits / n:.0f}%). The gap shows how much any smarter online policy could gain.",
       phase="Done", title=f"Best possible: {fb.hits} hits out of {n}", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
