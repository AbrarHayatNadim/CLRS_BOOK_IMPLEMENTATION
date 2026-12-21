"""Animation trace for randomized quicksort, driven by the real implementation's hook.
The array is read directly after each event (the sort is in place), so positions are the real ones."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from randomized_quicksort import SEED, Lcg, Stats, load, randomized_quicksort  # noqa: E402

sys.setrecursionlimit(10000)               # plain quicksort on sorted input recurses n deep
log = load(HERE.parent / "data" / "settlement_log.csv")
plain = randomized_quicksort(list(log), key=lambda x: x.minutes)
n, BW, Y = len(log), 130, 290
final = set()
st = Stats()
state = {"parts": 0}


def eid(rec):
    return "c" + rec.time.replace(":", "")


def x_of(slot):
    return row_x(n, slot, BW)


def span(a, b):
    return x_of(a) - 8, (b - a + 1) * (BW + 12) - 12 + 16


def place(p=None, r=None):
    for slot, rec in enumerate(log):
        s.set(eid(rec), x=x_of(slot))
        if slot in final:
            s.set(eid(rec), style="done")
        elif p is None or p <= slot <= r:
            s.set(eid(rec), style="default")
        else:
            s.set(eid(rec), style="muted")


def counters():
    s.count(comparisons=st.comparisons, partitions=st.partitions)


s = Scene("Randomized quicksort")
s.rect("range", 0, Y - 40, 10, 176, style="blue")
s.hide("range")
for slot, rec in enumerate(log):
    s.box(eid(rec), x_of(slot), Y, rec.time, sub=f"{rec.channel} RM{rec.amount_rm:,.0f}", w=BW, h=74)
    s.label(f"ix{slot}", x_of(slot) + BW / 2, Y + 160, f"A[{slot}]", size=13, anchor="middle")
s.set("c0909", style="active")
s.step("Before reconciliation, a payments team sorts each settlement log by time. Logs arrive <b>almost in order</b>: "
       "here only the 09:09 card payment came in late.",
       phase="Problem", title="Sort a nearly ordered settlement log", dur=3.4, still=True)
s.set("c0909", style="default")
s.set("c0931", style="red")
s.pointer("pv", "c0931", "fixed pivot", side="bottom", style="red")
s.step(f"Plain quicksort always pivots on the last record, 09:31, the <i>latest</i> time: almost every split is "
       f"lopsided. It would need <b>{plain.comparisons} comparisons</b> here, close to the n(n&minus;1)/2 = 28 worst case.",
       phase="The trap", title="Why plain quicksort struggles here", dur=3.6)
s.remove("pv")
s.set("c0931", style="default")
s.step(f"Randomized quicksort picks the pivot position with <b>RANDOM(p, r)</b> (a seeded generator, seed {SEED}), "
       "so no input order can make it consistently unlucky.",
       phase="Plan", title="RANDOMIZED-PARTITION: a random pivot", dur=3.0)


def hook(event, p, r, i):
    if event == "random":
        state["parts"] += 1
        place(p, r)
        x, w = span(p, r)
        s.set("range", x=x, w=w, label=f"A[{p}..{r}]")
        s.show("range")
        s.set(eid(log[i]), style="active")
        s.pointer("rnd", eid(log[i]), f"RANDOM = {i}", side="bottom")
        counters()
        s.step(f"RANDOM({p}, {r}) = <b>{i}</b>: the {log[i].time} record becomes the pivot.",
               phase=f"Partition {state['parts']}", title=f"RANDOMIZED-PARTITION A[{p}..{r}]",
               dur=2.0, still=(state["parts"] == 1))
    elif event == "to_end":
        place(p, r)
        s.set(eid(log[r]), style="red")
        if state["parts"] <= 3 and i != r:
            s.step(f"Exchange it with A[{r}] so the ordinary PARTITION can use the last slot as its pivot.", dur=1.5)
        s.remove("rnd")
    elif event == "pivot":
        final.add(i)
        place(p, r)
        counters()
        piv = log[i]
        s.pointer("pq", eid(piv), "in place", side="bottom", style="done")
        s.step(f"PARTITION puts {piv.time} in its final slot {i}: {i - p} earlier record(s) left, {r - i} later right."
               + (" A near-even split, unlike the fixed pivot's 7-to-0." if state["parts"] == 1 else ""),
               dur=2.4 if state["parts"] <= 3 else 1.8, still=(state["parts"] == 1))
        s.remove("pq")
    elif event == "single":
        final.add(p)


randomized_quicksort(log, key=lambda x: x.minutes, stats=st, rng=Lcg(SEED), on_step=hook)
s.hide("range")
place()
for rec in log:
    s.set(eid(rec), style="done")
counters()
s.count(plain=plain.comparisons)
big_r = randomized_quicksort(list(range(1000)), rng=Lcg(SEED)).comparisons
big_p = randomized_quicksort(list(range(1000))).comparisons
s.step(f"Log in time order with <b>{st.comparisons} comparisons</b> instead of {plain.comparisons}. On an already sorted "
       f"log of 1,000 records: <b>{big_r:,}</b> vs {big_p:,}.",
       phase="Done", title="Settlement log in time order", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
