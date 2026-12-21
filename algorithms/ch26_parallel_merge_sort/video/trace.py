"""Animation trace for P-MERGE-SORT on 8 gateway log events, driven by the real implementation's hook.
Small merges are summarised; the final P-MERGE is shown round by round: all placements at the same
recursion depth of P-MERGE-AUX are independent and happen in parallel."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from parallel_merge_sort import Keyed, lcg_keys, load, p_merge_sort  # noqa: E402

events = load(HERE.parent / "data" / "gateway_events.csv")
n, BW, AY, BY = len(events), 120, 150, 380
A = [Keyed(e.ms, k) for k, e in enumerate(events)]        # v = element id
ms = {k: e.ms for k, e in enumerate(events)}
s = Scene("Parallel merge sort")


def ax(i):
    return row_x(n, i, BW, gap=14)


for k, e in enumerate(events):
    s.box(f"e{k}", ax(k), AY, f"{e.ms} ms", sub=e.event, w=BW, h=70)
s.label("la", 40, AY - 22, "A: events as written by two servers", size=15, weight=800, style="muted")
s.step("A payment gateway's two servers wrote 8 events of one payment second out of order. Fraud checks need them "
       "in <b>time order</b>, sorted on a multi-core machine.",
       phase="Problem", title="Sort gateway log events by time", dur=4.0, still=True)

for g in range(4):
    s.rect(f"r2_{g}", ax(2 * g) - 6, AY - 8, 2 * BW + 14 + 12, 86, style="blue")
s.step("P-MERGE-SORT <b>spawns</b> the left half and calls the right half, recursively, so all halves are sorted "
       "at the same time. At the bottom: 4 pairs, merged in parallel.",
       phase="Divide", title="Spawn, call, sync: sort the halves in parallel", dur=3.4)

st = {"merge": None, "rounds": {}}


def hook(event, info):
    if event == "merge":
        st["merge"] = info
        st["rounds"] = {}
    elif event == "place":
        p1, r1, p2, r2, p3, q1, q2, q3, depth = info
        st["rounds"].setdefault(depth, []).append((A[q1].v, q3, info))
    elif event == "copied":
        p, q, r = info
        if r - p + 1 == n:
            return
        for i in range(p, r + 1):
            s.set(f"e{A[i].v}", x=ax(i), style="done" if r - p + 1 == 4 else "default")
        if (p, r) == (6, 7):                                    # all 4 pairs are merged
            s.count(merged_runs="4 × 2")
            s.step("The 4 pair merges ran in parallel; each pair is now in time order.", phase="Merge pairs", title="Merge 4 pairs in parallel", dur=2.6)
            s.remove(*[f"r2_{g}" for g in range(4)])
            for g in range(2):
                s.rect(f"r4_{g}", ax(4 * g) - 6, AY - 8, 4 * BW + 3 * 14 + 12, 86, style="blue")
            for k in range(n):
                s.set(f"e{k}", style="default")
            s.step("Next level: the two runs of 2 in each half are merged by <b>P-MERGE</b>, both halves at once.",
                   phase="Merge halves", title="Merge runs of 2 into runs of 4", dur=2.4)
        if (p, r) == (4, 7):
            for k in range(n):
                s.set(f"e{k}", style="done")
            s.count(merged_runs="2 × 4")
            s.step("Both halves sorted (green). One merge is left, and it is the expensive one: 8 events.",
                   phase="Merge halves", dur=2.8, still=True)


p_merge_sort(A, on_step=hook)
rounds = st["rounds"]

# Final P-MERGE in detail, from the rounds recorded by the hook.
s.remove("r4_0", "r4_1")
s.rect("runL", ax(0) - 6, AY - 8, 4 * BW + 3 * 14 + 12, 86, style="blue", label=None)
s.rect("runR", ax(4) - 6, AY - 8, 4 * BW + 3 * 14 + 12, 86, style="red", label=None)
for i in range(n):
    s.box(f"b{i}", ax(i), BY, "", sub=f"B[{i}]", w=BW, h=70, style="muted")
s.label("lb", 40, BY - 22, "B: merge buffer", size=15, weight=800, style="muted")
for k in range(n):
    s.set(f"e{k}", style="default")
s.counters = {}
s.count(round=0)
s.step("Final <b>P-MERGE</b> of the two sorted runs (blue, red) into a buffer B. A serial merge would take 8 dependent "
       "steps; P-MERGE splits the job instead.", phase="Parallel merge", title="P-MERGE: split the merge, not just the sort",
       dur=3.4)
order_pos = {}                                                # element id -> slot in A before the final merge
for i in range(n):
    order_pos[A[i].v] = i
# A now holds the final order; recover pre-merge slots from the recorded placements
pre = {}
for d, items in rounds.items():
    for k, q3, info in items:
        pre[k] = info[5]                                      # q1 = slot of x in A before the merge
placed = []
for d in sorted(rounds):
    items = rounds[d]
    for k, q3, info in items:
        s.box(f"g{k}", ax(pre[k]), AY, f"{ms[k]} ms", sub=events[k].event, w=BW, h=70, style="chosen")
    for k, q3, info in items:
        s.set(f"g{k}", x=ax(q3), y=BY, style="chosen")
        s.set(f"e{k}", style="muted")
    for k in placed:
        s.set(f"g{k}", style="done")
    placed += [k for k, _, _ in items]
    s.count(round=d + 1, placed=len(placed))
    if d == 0:
        k, q3, info = items[0]
        p1, r1, p2, r2 = info[:4]
        cap = (f"Round 1: x = <b>{ms[k]}</b>, the median of the longer run. Binary search in the other run finds "
               f"{info[6] - p2} smaller event, plus {info[5] - p1} before x in its own run: x goes to <b>B[{q3}]</b>.")
    else:
        names = ", ".join(f"{ms[k]} → B[{q3}]" for k, q3, _ in items)
        cap = (f"Round {d + 1}: the {len(items)} sub-merges left and right of earlier medians are independent, so they "
               f"run <b>in parallel</b>: {names}.")
    s.step(cap, phase="Parallel merge", dur=3.6 if d == 0 else 3.0, still=(d == 1))
for k in placed:
    s.set(f"g{k}", style="done")
s.step(f"All 8 events placed in <b>{len(rounds)} rounds</b> instead of 8 serial steps: each round halves the "
       "remaining pieces, and each needs only a binary search.", dur=3.0)
for i in range(n):
    k = A[i].v
    s.set(f"g{k}", y=AY)
s.hide(*[f"e{k}" for k in range(n)], *[f"b{i}" for i in range(n)], "lb", "runL", "runR")
s.set("la", text="A: events in time order")
w, sp = p_merge_sort([Keyed(e.ms, k) for k, e in enumerate(events)])
s.counters = {}
s.count(work=w, span=sp, parallelism=f"{w / sp:.2f}")
s.step(f"A parallel for copies B back into A. Whole sort: work <b>{w}</b> unit strands, span <b>{sp}</b>, "
       f"parallelism {w / sp:.2f}. Tiny inputs have little parallelism; large ones have plenty.",
       phase="Copy back", title="Sorted: work and span", dur=3.6)

rows = []
for m in (1024, 16384):
    keys = lcg_keys(m, seed=2026)
    rows.append((m, *p_merge_sort(keys)))
s.label("bh", 640, 300, "Span and work as the log grows (benchmark keys from a documented LCG)", size=18,
        anchor="middle", weight=800)
cards = [(len(events), w, sp)] + rows
for j, (m, w2, s2) in enumerate(cards):
    x = row_x(3, j, 360, gap=24)
    s.box(f"bm{j}", x, 330, f"span {s2:,}", sub=f"n = {m:,} events · work {w2:,}", w=360, h=90,
          style="blue" if j == 0 else "done")
    s.label(f"bp{j}", x + 180, 455, f"parallelism ≈ {w2 / s2:,.2f}" if j == 0 else f"parallelism ≈ {w2 / s2:,.0f}",
            size=17, anchor="middle", weight=700)
s.step(f"Time order restored: 87 ms (S2 auth) first, 918 ms (S1 settle) last. With 16,384 events the span is only "
       f"<b>{rows[1][2]}</b> against work {rows[1][1]:,}: parallelism ≈ {rows[1][1] / rows[1][2]:.0f}, growing as n / lg² n.",
       phase="Done", title="Events in time order", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
