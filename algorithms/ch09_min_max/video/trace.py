"""Animation trace for simultaneous min and max, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from min_max import Stats, load, min_max, naive_comparisons  # noqa: E402

ticks = load(HERE.parent / "data" / "ticks.csv")
n, W, Y = len(ticks), 104, 220
s = Scene("Simultaneous minimum and maximum")
ids = [f"t{i}" for i in range(n)]
for i, t in enumerate(ticks):
    s.box(ids[i], row_x(n, i, W), Y, f"{t.price:.2f}", sub=t.time, w=W, h=70)
s.label("unit", 640, Y - 80, "MAYBANK price ticks (RM), in time order", size=16, anchor="middle", weight=700)
s.count(comparisons=0)
s.step("A day of price ticks for one stock. The risk report needs the day's <b>low and high</b> with as few comparisons as possible.",
       phase="Problem", title="Find the day's low and high", dur=3.6, still=True)

# summary cards for the running answer
s.box("LO", 380, 430, "-", sub="lowest so far", w=200, h=80, style="blue")
s.box("HI", 700, 430, "-", sub="highest so far", w=200, h=80, style="red")
s.step("Two separate scans would cost 2(n &minus; 1) = <b>18</b> comparisons. Instead, take the ticks <i>in pairs</i>: 3 comparisons per 2 ticks.",
       phase="Plan", title="Pairs: 3 comparisons for every 2 ticks", dur=3.6)

st = Stats()
pair_no = {"k": 0}


def show(lo, hi):
    s.set("LO", text=f"{ticks[lo].price:.2f}", sub=f"low at {ticks[lo].time}")
    s.set("HI", text=f"{ticks[hi].price:.2f}", sub=f"high at {ticks[hi].time}")
    s.pointer("pmin", ids[lo], "low", side="bottom", style="blue")
    s.pointer("pmax", ids[hi], "high", side="bottom", style="red")
    s.count(comparisons=st.comparisons)


def hook(event, i, j, lo, hi):
    if event == "init":
        show(lo, hi)
        s.set(ids[0], style="done"); s.set(ids[1], style="done")
        s.step(f"Even count: compare the first two ticks once. {ticks[lo].price:.2f} becomes the low and {ticks[hi].price:.2f} the high. <b>1 comparison</b>.",
               phase="Set up", title="Start with the first pair", dur=3.0)
        s.set(ids[0], style="default"); s.set(ids[1], style="default")
        return
    small, large = i, j
    a = min(small, large)
    detail = pair_no["k"] < 3
    if event == "pair":
        pair_no["k"] += 1
        k = pair_no["k"]
        s.rect(f"pair{k}", row_x(n, a, W) - 8, Y - 10, 2 * W + 12 + 16, 90, style="blue", label="")
        s.set(ids[small], style="active"); s.set(ids[large], style="active")
        s.pointer(f"ps{k}", ids[small], "smaller"); s.pointer(f"pl{k}", ids[large], "larger")
        s.count(comparisons=st.comparisons)
        if detail:
            s.step(f"Compare the pair with each other: {ticks[small].price:.2f} &lt; {ticks[large].price:.2f}. "
                   f"Only the <b>smaller</b> can be a new low, only the <b>larger</b> a new high.",
                   phase=f"Pair {pair_no['k']}", title=f"Pair {pair_no['k']}: ticks {a + 1} and {a + 2}", dur=3.0,
                   still=(pair_no["k"] == 1))
    elif event == "min":
        if detail:
            show(lo, hi)
            new = lo == small
            s.set(ids[small], style="chosen" if new else "muted")
            s.step(f"Smaller vs low: {ticks[small].price:.2f} {'is below' if new else 'is not below'} the low. "
                   + (f"New low <b>{ticks[lo].price:.2f}</b>." if new else "Low unchanged."), dur=2.6)
    elif event == "max":
        show(lo, hi)
        s.set(ids[large], style="chosen" if hi == large else "muted")
        if detail:
            s.step(f"Larger vs high: {ticks[large].price:.2f} {'beats' if hi == large else 'does not beat'} the high. "
                   f"{'New high <b>' + format(ticks[hi].price, '.2f') + '</b>.' if hi == large else 'High unchanged.'} "
                   f"This pair cost exactly 3 comparisons.", dur=2.8, still=(pair_no["k"] == 2))
        else:
            s.step(f"Pair {pair_no['k']} (ticks {a + 1}, {a + 2}): 3 comparisons. Low is now <b>{ticks[lo].price:.2f}</b>, "
                   f"high is <b>{ticks[hi].price:.2f}</b>.", phase=f"Pair {pair_no['k']}",
                   title=f"Pair {pair_no['k']}: ticks {a + 1} and {a + 2}", dur=2.6)
        k = pair_no["k"]
        s.remove(f"pair{k}", f"ps{k}", f"pl{k}")
        for k in (small, large):
            s.set(ids[k], style="default")


lo, hi = min_max(ticks, key=lambda t: t.price, stats=st, on_step=hook)
for k in range(n):
    s.set(ids[k], style="muted")
s.set(ids[lo], style="blue"); s.set(ids[hi], style="red")
show(lo, hi)
s.set("LO", style="done"); s.set("HI", style="done")
s.step(f"Day's low RM {ticks[lo].price:.2f} at {ticks[lo].time}, high RM {ticks[hi].price:.2f} at {ticks[hi].time}: "
       f"<b>{st.comparisons} comparisons</b> instead of {naive_comparisons(n)}, about 3n/2 instead of 2n.",
       phase="Done", title="Low and high found", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
