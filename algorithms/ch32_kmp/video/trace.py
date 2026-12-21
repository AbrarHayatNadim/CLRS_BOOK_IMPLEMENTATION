"""Animation trace for Knuth-Morris-Pratt, driven by the real implementation's hooks.
Top: the uplink status log (text T). Middle: the pattern, placed at the current shift.
Bottom: the prefix function pi[q] for q = 1..m."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from kmp import Stats, compute_prefix_function, kmp_matcher, load  # noqa: E402

P, polls = load(HERE.parent / "data")
T = "".join(v for _, v in polls)
n, m = len(T), len(P)
BW, GAP, TY, PY, FY = 60, 4, 112, 226, 360


def x(i):
    return row_x(n, i, BW, GAP)


s = Scene("Knuth-Morris-Pratt matching")
for i, (tm, v) in enumerate(polls):
    s.box(f"t{i}", x(i), TY, v, w=BW, h=56, tag=tm)
s.label("tl", x(0), TY - 14, "uplink status, polled once a minute (U = up, D = down)", size=15, weight=700)
s.step(f"The network team wants an alert whenever an uplink is <b>flapping</b>: the status log shows "
       f"<b>{' '.join(P)}</b>, up and down in alternation. The log arrives poll by poll.", phase="Problem",
       title="Detect a flapping network link", dur=3.4, still=True)

# ------------------------------------------------------------------ prefix function table
s.label("fl", x(0), FY - 16, "prefix function: π[q] = longest border of the first q pattern characters", size=15,
        weight=700, style="blue")
s.box("hq", x(0), FY, "q", w=2 * BW + GAP, h=34, style="muted")
s.box("hP", x(0), FY + 42, "P[q]", w=2 * BW + GAP, h=44, style="muted")
s.box("hpi", x(0), FY + 96, "π[q]", w=2 * BW + GAP, h=44, style="muted")
for q in range(1, m + 1):
    s.box(f"q{q}", x(q + 1), FY, str(q), w=BW, h=34, style="muted")
    s.box(f"P{q}", x(q + 1), FY + 42, P[q - 1], w=BW, h=44, style="blue")
    s.box(f"pi{q}", x(q + 1), FY + 96, "0" if q == 1 else "", w=BW, h=44, style="default" if q == 1 else "muted")
st = Stats()
s.step("Before scanning, KMP studies the pattern alone. π[q] tells how much of the pattern is still matched "
       "if a mismatch happens after q matched characters.", phase="Prefix function",
       title="COMPUTE-PREFIX-FUNCTION", dur=3.2)


def pi_hook(event, q, k):
    for j in range(1, m + 1):
        s.set(f"P{j}", style="blue" if j <= q else "muted")
        s.set(f"pi{j}", style=s.el[f"pi{j}"]["style"] if s.el[f"pi{j}"]["style"] != "active" else "default")
    for j in range(1, k + 1):
        s.set(f"P{j}", style="done")
        s.set(f"P{q - k + j}", style="chosen" if q - k + j > k else "done")
    s.set(f"pi{q}", text=str(k), style="active")
    s.count(q=q, comparisons=st.comparisons)
    w = P[:q]
    if k:
        cap = (f"q = {q}: in \"{w}\" the prefix \"{P[:k]}\" is also a suffix (green / orange), so π[{q}] = <b>{k}</b>: "
               f"after matching \"{w}\", the last {k} characters already start a new match.")
    else:
        cap = f"q = {q}: no proper prefix of \"{w}\" is also its suffix, so π[{q}] = <b>0</b>."
    s.step(cap, phase="Prefix function", title=f"π[{q}] = {k}", dur=3.0 if k else 2.4, still=(q == m))


pi = compute_prefix_function(P, st, on_step=pi_hook)
for j in range(1, m + 1):
    s.set(f"P{j}", style="blue")
    s.set(f"pi{j}", style="default")
for k in range(m):
    s.box(f"p{k}", x(k), PY, P[k], w=BW, h=56, style="blue")
s.count(q=0, comparisons=st.comparisons, alerts=0)
s.step(f"π = [{', '.join(map(str, pi[1:]))}]. Now KMP-MATCHER reads the log once, left to right. q counts how many "
       f"pattern characters are matched so far; the text pointer never moves back.", phase="Scan",
       title="KMP-MATCHER: one pass over the log", dur=3.2)

alerts = []
covered = set()
DETAIL_CHAR = {0, 1, 5}
nfall = [0]


def place(shift, upto_green, red=None):
    for k in range(m):
        col = shift + k
        s.set(f"p{k}", x=x(min(col, n - 1)))
        if col >= n:
            s.hide(f"p{k}")
        else:
            s.show(f"p{k}")
        s.set(f"p{k}", style="done" if k < upto_green else ("red" if k == red else "blue"))


def paint_text(i, extra=None):
    for j in range(n):
        s.set(f"t{j}", style="done" if j in covered else "default")
    if extra:
        for j, stl in extra.items():
            s.set(f"t{j}", style=stl)


def mark_pi(q):
    for j in range(1, m + 1):
        s.set(f"pi{j}", style="active" if j == q else "default")


def scan_hook(event, i, *a):
    tm = polls[i][0]
    if event == "fall":
        q_old, q_new = a
        if q_new:
            nfall[0] += 1
        place(i - q_old, q_old, red=q_old)
        paint_text(i, {**{j: "done" for j in range(i - q_old, i)}, i: "red"})
        mark_pi(q_old)
        s.count(q=q_old, comparisons=st.comparisons, alerts=len(alerts))
        cap = (f"{tm}: T = {T[i]} but the pattern expects {P[q_old]}. Do not re-read the log: "
               f"π[{q_old}] = <b>{q_new}</b>, so keep \"{P[:q_new]}\" matched and slide the pattern "
               f"{q_old - q_new} places right." if q_new else
               f"{tm}: T = {T[i]} ≠ {P[q_old]} and π[{q_old}] = 0: nothing can be kept, start over at q = 0.")
        s.step(cap, phase=f"Poll {i}", title=f"Mismatch at {tm}: fall back q = π[{q_old}] = {q_new}",
               dur=3.6 if (q_new and nfall[0] == 1) else 2.2, still=bool(q_new) and nfall[0] == 1)
    elif event == "char":
        q, ok = a
        mark_pi(0)
        if ok:
            place(i - q + 1, q)
            paint_text(i, {**{j: "done" for j in range(i - q + 1, i)}, i: "active"})
            cap = f"{tm}: {T[i]} matches P[{q}]: q = <b>{q}</b> of {m}."
        else:
            place(i, 0, red=0)
            paint_text(i, {i: "red"})
            cap = f"{tm}: {T[i]} ≠ {P[0]}, q stays 0. Move on to the next poll."
        s.count(q=q, comparisons=st.comparisons, alerts=len(alerts))
        if q == m:
            return
        s.step(cap, phase=f"Poll {i}", title=f"Read {tm}: q = {q}", dur=2.6 if i in DETAIL_CHAR else 1.5)
    elif event == "match":
        shift = a[0]
        alerts.append(shift)
        covered.update(range(shift, shift + m))
        paint_text(i)
        place(shift, m)
        mark_pi(m)
        s.count(q=m, comparisons=st.comparisons, alerts=len(alerts))
        extra = (f" Then q = π[{m}] = {pi[m]}: \"{P[:pi[m]]}\" is kept for an overlapping match.")
        s.step(f"{tm}: q = {m}, the whole pattern matched at shift <b>{shift}</b>: <b>flapping alert</b>."
               + extra, phase=f"Poll {i}", title=f"Alert at {tm}", dur=3.4 if len(alerts) < 3 else 2.6,
               still=len(alerts) == 2)


shifts = kmp_matcher(T, P, st, on_step=scan_hook, pi=pi)
for k in range(m):
    s.hide(f"p{k}")
mark_pi(0)
for j in range(n):
    s.set(f"t{j}", style="done" if j in covered else "muted")
times = [polls[sh + m - 1][0] for sh in shifts]
s.count(q="-", comparisons=st.comparisons, alerts=len(shifts))
s.step(f"<b>{len(shifts)} flapping alerts</b> at {', '.join(times)} (shifts {', '.join(map(str, shifts))}; the first two "
       f"overlap). The log pointer never moved back over the {n} polls: Θ(n) matching after Θ(m) preprocessing.",
       phase="Done", title="Flapping detected three times", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
