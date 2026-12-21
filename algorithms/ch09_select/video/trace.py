"""Animation trace for deterministic SELECT (median of medians), driven by the real implementation's hook.

The top-level call is shown in full (groups as columns, sorted groups, median of medians,
partition). Deeper calls on the kept side are shown one step per event; the small
median-of-medians sub-calls are summarised by their result.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from select_linear import Stats, load, nearest_rank, select  # noqa: E402

reqs = load(HERE.parent / "data" / "latency.csv")
B = list(reqs)                                    # the array SELECT rearranges
n = len(B)
RANK = nearest_rank(n, 95)
G = n // 5                                        # 4 groups at the top level
GW, GH, GX, GY, CW, RH = 118, 56, 0, 122, 150, 70  # grid geometry
GX = 640 - (G * CW - (CW - GW)) / 2
LW, LY1, LY2 = 100, 210, 330                      # line layout: two rows of 10


def grid_xy(k):
    return GX + (k % G) * CW, GY + (k // G) * RH


def line_xy(k):
    return row_x(10, k % 10, LW), (LY1 if k < 10 else LY2)


def place(layout, w, h):
    for k, x in enumerate(B):
        px, py = layout(k)
        s.set(x.id, x=px, y=py, w=w, h=h)


s = Scene("Linear-time SELECT")
for k, x in enumerate(B):
    px, py = grid_xy(k)
    s.box(x.id, px, py, str(x.ms), sub=x.id, w=GW, h=GH)
s.count(comparisons=0, calls=0, rank=RANK)
s.step(f"20 payment-API response times (ms). The SLO report needs the <b>p95</b>: the {RANK}th fastest of {n}, "
       f"with a <i>worst-case</i> linear-time guarantee.", phase="Problem", title="p95 latency, guaranteed linear time",
       dur=3.6, still=True)

for c in range(G):
    s.rect(f"col{c}", GX + c * CW - 8, GY - 30, GW + 16, 5 * RH - (RH - GH) + 38, style="blue", label=f"group {c + 1}")
s.step("Read the array row by row (4 per row). With g = 20/5 = 4, each <b>column</b> A[j], A[j+4], ..., A[j+16] is one group of 5.",
       phase="Plan", title="Groups of 5 are the columns", dur=3.4)

st = Stats()
state = {"i": RANK}


def hook(ev, info):
    if not info["main"]:
        return                                     # median-of-medians sub-calls: shown by their result
    d, p, r = info["depth"], info["p"], info["r"]
    s.count(comparisons=st.comparisons, calls=st.calls, rank=info["i"])
    if d == 0 and ev == "groups":
        place(grid_xy, GW, GH)
        s.rect("mid", GX - 18, GY + 2 * RH - 10, G * CW - (CW - GW) + 36, GH + 20, style="red", label="")
        for k in range(2 * G, 3 * G):
            s.set(B[k].id, style="blue")
        s.step("Sort each group (column) top to bottom: at most 10 comparisons per group. "
               "The group <b>medians</b> now fill the middle row, the middle fifth of A.",
               phase="Groups", title="Sort each group of 5", dur=3.4, still=True)
    elif d == 0 and ev == "pivot":
        x = info["x"]
        for k in range(2 * G, 3 * G):
            s.set(B[k].id, style="muted" if B[k] is not x else "chosen")
        s.pointer("px", x.id, "median of medians")
        s.step(f"A recursive SELECT on the 4 medians returns their median, <b>{x.ms} ms</b>. Half the groups have "
               f"3 items &le; {x.ms}, half have 3 items &ge; it, so neither side can be tiny.",
               phase="Pivot", title="Median of medians is the pivot", dur=3.4)
        for k in range(n):
            s.set(B[k].id, style="default")
        s.set(x.id, style="chosen")
    elif ev == "partition":
        q, k = info["q"], info["k"]
        if d == 0:
            for c in range(G):
                s.remove(f"col{c}")
            s.remove("mid", "px")
            s.label("hdr", 640, LY1 - 60, "Array A after partitioning: read row 1, then row 2", size=16, anchor="middle", weight=700)
            s.label("leg", 640, LY2 + 110, "blue = at most the pivot  ·  grey = out of play", size=15, anchor="middle", style="blue", weight=700)
        place(line_xy, LW, 64)
        for t in range(n):
            s.set(B[t].id, style="muted" if not p <= t <= r else "blue" if t < q else "default")
        s.set(B[q].id, style="chosen")
        s.pointer(f"pq{d}", B[q].id, "pivot")
        i = info["i"]
        go = "right" if i > k else "left"
        s.step(f"PARTITION-AROUND {B[q].ms} ms: it lands at rank <b>{k}</b> of this range. We want rank {i}, so keep the "
               f"<b>{go}</b> side" + (f" and look for rank {i} &minus; {k} = {i - k}." if i > k else "."),
               phase=f"Level {d + 1}", title=f"Level {d + 1}: partition around {B[q].ms} ms", dur=3.4, still=(d == 0))
        s.remove(f"pq{d}")
    elif ev == "peel":
        q = info["q"]
        place(line_xy, LW, 64)
        for t in range(n):
            s.set(B[t].id, style="muted" if not p <= t <= r else "default")
        s.set(B[q].id, style="active")
        s.step(f"{r - p + 1} items is not a multiple of 5, so move the minimum ({B[q].ms} ms) to the front and drop it. "
               f"Rank wanted becomes {info['i'] - 1}.", phase=f"Level {d + 1}", title=f"Level {d + 1}: peel off the minimum",
               dur=3.0)
    elif ev == "pivot" and d > 0:
        x = info["x"]
        place(line_xy, LW, 64)
        for t in range(n):
            s.set(B[t].id, style="muted" if not p <= t <= r else "default")
        s.set(x.id, style="chosen")
        s.pointer(f"pm{d}", x.id, "median of medians")
        s.step(f"Now {r - p + 1} items: {info['g']} group{'s' if info['g'] > 1 else ''} of 5, sorted; the median of their "
               f"medians is <b>{x.ms} ms</b>.", phase=f"Level {d + 1}", title=f"Level {d + 1}: groups and pivot", dur=3.0)
        s.remove(f"pm{d}")
    elif ev == "found":
        q = info["q"]
        place(line_xy, LW, 64)
        for t in range(n):
            s.set(B[t].id, style="muted" if t != q else "done")
        s.step(f"Only {r - p + 1} items left and we want the smallest of them: <b>{B[q].ms} ms</b> is the answer.",
               phase=f"Level {d + 1}", title=f"Level {d + 1}: answer found", dur=3.0)


x = select(B, 0, n - 1, RANK, key=lambda q: q.ms, stats=st, on_step=hook)
q = B.index(x)
for t in range(n):
    s.set(B[t].id, style="done" if t == q else "blue" if t < q else "muted")
s.count(comparisons=st.comparisons, calls=st.calls, rank=RANK)
s.step(f"p95 latency = <b>{x.ms} ms</b> ({x.id}): 18 requests were faster, 1 slower. {st.comparisons} comparisons in "
       f"{st.calls} SELECT calls, within the 500 ms objective, with a worst-case O(n) bound.", phase="Done", title="p95 found", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
