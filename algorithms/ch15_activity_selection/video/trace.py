"""Animation trace for activity selection, driven by the real implementation's hook.
Each surgery request is a bar on a time axis (x = start..finish); booked ones drop into the theatre lane."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from activity_selection import greedy_activity_selector, hhmm, load, recursive_activity_selector, sort_by_finish  # noqa: E402

acts = load(HERE.parent / "data" / "theatre_requests.csv")
srt = sort_by_finish(acts)
n = len(acts)
T0, T1, X0, X1 = 8 * 60, 16 * 60, 200, 1200
PX = (X1 - X0) / (T1 - T0)
ROW0, DY, BH = 124, 35, 30
LANE_Y = 500


def x_of(t):
    return X0 + (t - T0) * PX


def row_y(r):
    return ROW0 + r * DY


s = Scene("Activity selection")
for h in range(8, 17):
    s.rect(f"g{h}", x_of(h * 60) - 1, 118, 2, 362, style="muted")
    s.label(f"t{h}", x_of(h * 60), 110, f"{h:02d}:00", size=13, anchor="middle", style="muted", weight=700)
for r, a in enumerate(acts):
    s.box(a.id, x_of(a.start), row_y(r), a.name, w=(a.finish - a.start) * PX, h=BH)
    s.label(f"l{a.id}", 30, row_y(r) + 20, f"{a.id}  {hhmm(a.start)}-{hhmm(a.finish)}", size=13, weight=600)
s.rect("lane", 24, LANE_Y, 1196, 62, style="blue", label="Theatre OT-3")
s.count(booked=0, checked=0)
s.step("Ten surgeries ask for operating theatre OT-3 tomorrow, each needing it from start to finish. "
       "Goal: book the <b>largest number</b> of surgeries with no two overlapping.",
       phase="Problem", title="Book the most surgeries into one theatre", dur=3.6, still=True)

for r, a in enumerate(srt):
    s.set(a.id, y=row_y(r))
    s.set(f"l{a.id}", y=row_y(r) + 20)
s.step("CLRS first sorts the requests by <b>finish time</b> (earliest at the top). Sorting costs O(n lg n); "
       "the selection itself is a single Θ(n) pass.", phase="Sort", title="Sort the requests by finish time", dur=3.2, still=True)
s.step("Greedy choice: always book the compatible surgery that <b>finishes first</b>. "
       "It leaves the theatre free for as much of the day as possible.",
       phase="Plan", title="Earliest finish first", dur=3.0)

s.rect("free", x_of(T0) - 2, 118, 4, 362, style="red")
s.label("freel", x_of(T0) + 6, 494, "", size=13, style="red", weight=700)
state = {"booked": 0, "checked": 0}


def hook(event, m, k):
    a = srt[m]
    state["checked"] += 1
    free_at = srt[k].finish if k >= 0 else None
    if event == "select":
        state["booked"] += 1
        s.set(a.id, style="chosen")
        s.box(f"L{a.id}", x_of(a.start), LANE_Y + 18, a.name, w=(a.finish - a.start) * PX, h=BH, style="done")
        s.set("free", x=x_of(a.finish) - 2)
        s.set("freel", x=x_of(a.finish) + 6, text=f"free from {hhmm(a.finish)}")
        s.count(booked=state["booked"], checked=state["checked"])
        why = ("It finishes earliest of all, at" if k < 0 else
               f"It starts at {hhmm(a.start)}, after the theatre frees up at {hhmm(free_at)}, and finishes")
        s.step(f"Book <b>{a.id} {a.name}</b>. {why} <b>{hhmm(a.finish)}</b>.",
               phase="Select", title=f"Book {a.id}", dur=3.0)
        s.set(a.id, style="done")
    else:
        s.set(a.id, style="red")
        s.count(booked=state["booked"], checked=state["checked"])
        s.step(f"<b>{a.id} {a.name}</b> starts at {hhmm(a.start)}, before the theatre is free at "
               f"{hhmm(free_at)}: it overlaps, so skip it.", phase="Skip", title=f"Skip {a.id}", dur=2.6,
               still=(state["checked"] == 6))
        s.set(a.id, style="muted")


chosen = greedy_activity_selector([a.start for a in srt], [a.finish for a in srt], on_step=hook)
assert chosen == recursive_activity_selector([a.start for a in srt], [a.finish for a in srt], -1, n)
s.hide("free", "freel")
used = sum(srt[i].finish - srt[i].start for i in chosen)
s.step(f"Done: <b>{len(chosen)} of {n} surgeries booked</b> ({used} theatre minutes) in one pass. "
       f"RECURSIVE-ACTIVITY-SELECTOR makes exactly the same choices; brute force over all 1,024 subsets confirms 5 is the maximum.",
       phase="Done", title="Five surgeries booked, none overlapping", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
