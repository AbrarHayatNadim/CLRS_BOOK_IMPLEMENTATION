"""Animation trace for randomized select, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from randomized_select import LCG, SEED, Stats, load, randomized_select  # noqa: E402

listings = load(HERE.parent / "data" / "listings.csv")
B = list(listings)                                   # the array the algorithm rearranges
n, W, Y = len(B), 118, 250
want = {"i": (n + 1) // 2, "round": 0}
s = Scene("Randomized select")


def place(p=None, r=None):
    """Move every card to its current slot in B; mute cards outside A[p..r]."""
    for k, x in enumerate(B):
        s.set(x.id, x=row_x(n, k, W))
        if p is not None and not p <= k <= r:
            s.set(x.id, style="muted")


for k, x in enumerate(B):
    s.box(x.id, row_x(n, k, W), Y, f"{x.price_k}k", sub=x.area, w=W, h=74)
s.label("hdr", 640, Y - 90, "Condo asking prices (RM), in listing order", size=16, anchor="middle", weight=700)
s.count(partitions=0, comparisons=0, rank=want["i"])
s.step("Nine condo listings in Klang Valley. The agency wants the <b>median asking price</b>: the 5th cheapest. "
       "Sorting all of them is more work than needed.", phase="Problem", title="Median price without sorting", dur=3.6, still=True)
s.step("Randomized select: partition around a <i>random</i> pivot, keep only the side that holds rank 5, repeat. "
       "On average each round throws away a constant fraction.", phase="Plan", title="Partition, then keep one side", dur=3.6)

st = Stats()


def hook(event, p, r, q):
    if event == "pivot":
        want["round"] += 1
        rd = want["round"]
        s.rect(f"rng{rd}", row_x(n, p, W) - 10, Y - 22, (r - p + 1) * (W + 12) - 12 + 20, 128, style="blue")
        s.label(f"rl{rd}", row_x(n, p, W) - 6, Y + 132, f"in play: A[{p + 1}..{r + 1}], looking for rank {want['i']}",
                size=15, style="blue", weight=700)
        piv = B[q]
        s.set(piv.id, style="active")
        s.pointer("pp", piv.id, "random pivot")
        s.count(partitions=st.partitions, comparisons=st.comparisons, rank=want["i"])
        s.step(f"Round {rd}: RANDOM picks <b>{piv.area}</b> (RM {piv.price_k}k) as the pivot among the "
               f"{r - p + 1} listings still in play.", phase=f"Round {rd}", title=f"Round {rd}: pick a random pivot",
               dur=3.0)
    elif event == "partition":
        rd = want["round"]
        piv = B[q]
        place(p, r)
        s.set("hdr", text="Array A, rearranged in place by PARTITION")
        for k in range(p, r + 1):
            s.set(B[k].id, style="blue" if k < q else "default")
        s.set(piv.id, style="chosen")
        k = q - p + 1
        s.count(partitions=st.partitions, comparisons=st.comparisons, rank=want["i"])
        s.step(f"Partition ({r - p} comparisons): cheaper listings to the left, dearer to the right. "
               f"The pivot is now exactly the <b>{k}{'st' if k == 1 else 'nd' if k == 2 else 'rd' if k == 3 else 'th'} cheapest</b> of this range.",
               title=f"Round {rd}: partition around RM {piv.price_k}k", dur=3.4, still=(rd == 1))
        i = want["i"]
        if i == k:
            return
        s.remove("pp", f"rng{rd}", f"rl{rd}")
        if i < k:
            keep, side = (p, q - 1), "left"
            for t in range(q, r + 1):
                s.set(B[t].id, style="muted")
            note = f"Rank {i} &lt; {k}: the median is among the cheaper listings. Discard the pivot and everything to its right."
        else:
            keep, side = (q + 1, r), "right"
            for t in range(p, q + 1):
                s.set(B[t].id, style="muted")
            want["i"] = i - k
            note = (f"Rank {i} &gt; {k}: the median is dearer than the pivot. Discard the left part and "
                    f"look for rank {i} &minus; {k} = <b>{want['i']}</b> on the right.")
        for t in range(keep[0], keep[1] + 1):
            s.set(B[t].id, style="default")
        s.count(rank=want["i"])
        s.step(note, title=f"Round {rd}: keep the {side} side", dur=3.4, still=(rd == 2))
    elif event == "found":
        rd = want["round"]
        s.remove("pp", f"rng{rd}", f"rl{rd}")
        for t in range(p, r + 1):
            if t != q:
                s.set(B[t].id, style="muted")
        s.set(B[q].id, style="done")
        s.step(f"The pivot's rank in its range equals the rank we want ({want['i']}), so it <b>is</b> the median. Stop: no more partitioning.",
               title=f"Round {rd}: pivot rank matches", dur=3.2)


med = randomized_select(B, 0, n - 1, want["i"], key=lambda x: x.price_k, stats=st, rng=LCG(SEED), on_step=hook)
q = B.index(med)
for k, x in enumerate(B):
    s.set(x.id, style="done" if k == q else "blue" if k < q else "muted")
for rd in range(1, want["round"] + 1):
    s.remove(f"rng{rd}")
s.label("lt", row_x(n, 0, W), Y + 120, f"{q} cheaper (not sorted)", size=15, style="blue", weight=700)
s.label("gt", row_x(n, n - 1, W) + W, Y + 120, f"{n - 1 - q} dearer (not sorted)", size=15, anchor="end", weight=700)
s.count(partitions=st.partitions, comparisons=st.comparisons, rank=want["i"])
s.step(f"Median asking price: <b>RM {med.price_k}k ({med.area})</b> after {st.partitions} partitions and "
       f"{st.comparisons} comparisons. The other listings were never fully sorted.",
       phase="Done", title="Median found", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
