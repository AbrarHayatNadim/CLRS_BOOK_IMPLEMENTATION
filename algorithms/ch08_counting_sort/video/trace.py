"""Animation trace for counting sort, driven by the real implementation's hook.
Rows: input A (arrival order), count array C (one cell per grade), output B."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from counting_sort import MAX_GRADE, counting_sort, load  # noqa: E402

apps = load(HERE.parent / "data" / "loan_queue.csv")
n, k = len(apps), MAX_GRADE
BW, CW = 100, 110
AY, CY, BY = 112, 286, 452
state = {"counted": 0, "placed": 0, "seen": {}, "tie": False}


def ax(i):
    return row_x(n, i, BW)


def cx(i):
    return row_x(k + 1, i, CW)


s = Scene("Counting sort")
s.label("lA", 34, AY + 38, "A", size=20, weight=800)
s.label("lC", 34, CY + 38, "C", size=20, weight=800)
s.label("lB", 34, BY + 38, "B", size=20, weight=800)
for j in range(n):                       # empty output slots first, so moving cards are drawn on top
    s.box(f"slot{j}", ax(j), BY, "", w=BW, h=64, style="muted")
    s.label(f"bi{j}", ax(j) + BW / 2, BY + 84, f"B[{j}]", size=13, anchor="middle")
for j, a in enumerate(apps):
    s.box(f"a{j}", ax(j), AY, str(a.grade), sub=a.app_id, w=BW, h=64)
for g in range(k + 1):
    s.box(f"c{g}", cx(g), CY, "0", sub=f"grade {g}", w=CW, h=64)
s.hide(*[f"c{g}" for g in range(k + 1)], "lC")
s.step("Ten loan applications in arrival order, each with a risk grade from <b>0 (best) to 5</b>. The credit team "
       "must work best grade first, and equal grades in arrival order.",
       phase="Problem", title="Order loan applications by risk grade", dur=3.4, still=True)
s.show(*[f"c{g}" for g in range(k + 1)], "lC")
s.step("Grades are small integers, so instead of comparing applications we <b>count</b> them: one counter C[g] per grade.",
       phase="Plan", title="COUNTING-SORT: count, add up, place", dur=2.8)


def hook(event, i, v, C):
    if event == "count":
        state["counted"] += 1
        s.set(f"c{v}", text=str(C[v]))
        if state["counted"] <= 3:
            s.set(f"a{i}", style="active")
            s.set(f"c{v}", style="chosen")
            s.step(f"{apps[i].app_id} has grade {v}: C[{v}] goes up to <b>{C[v]}</b>.",
                   phase="1. Count", title="Count each grade", dur=1.5)
            s.set(f"a{i}", style="default")
            s.set(f"c{v}", style="default")
        elif state["counted"] == n:
            s.step(f"After one pass over all {n} applications, C[g] = how many have grade g: "
                   f"<b>{', '.join(map(str, C))}</b>.", dur=2.6)
    elif event == "prefix":
        s.set("c0", style="blue")
        s.set(f"c{i}", text=str(C[i]), style="blue")
        last = i == k
        s.step((f"Running sum: C[{i}] = C[{i}] + C[{i - 1}] = <b>{C[i]}</b>, the number of applications with grade ≤ {i}."
                if i == 1 else f"C[{i}] = <b>{C[i]}</b>.") +
               (" Each C[g] now says where the <i>last</i> grade-g application goes." if last else ""),
               phase="2. Add up", title="Running sums tell each grade where it ends", dur=2.6 if i == 1 or last else 1.2,
               still=last)
    elif event == "place":
        state["placed"] += 1
        p = state["placed"]
        g = apps[i].grade
        s.set(f"a{i}", x=ax(v), y=BY, style="done")
        s.set(f"c{g}", text=str(C[g]), style="chosen")
        first_tie = g in state["seen"] and not state["tie"]
        if p <= 3 or first_tie:
            note = ""
            if p == 1:
                note = " Working from the back is what keeps ties in arrival order."
            elif first_tie:
                state["tie"] = True
                note = (f" It lands just left of {state['seen'][g]}, which arrived later: equal grades keep their "
                        f"arrival order, so the sort is <b>stable</b>.")
            s.step(f"Take A[{i}] = {apps[i].app_id} (grade {g}): put it in B[{v}] and decrease C[{g}] to {C[g]}.{note}",
                   phase="3. Place", title="Place items from the back of A", dur=3.0 if note else 1.8,
                   still=first_tie)
        else:
            s.step(f"{apps[i].app_id} (grade {g}) goes to B[{v}].", dur=1.1)
        s.set(f"c{g}", style="blue")
        state["seen"][g] = apps[i].app_id


out = counting_sort(apps, k, key=lambda a: a.grade, on_step=hook)
for j in range(n):
    s.set(f"a{j}", style="done")
s.step(f"Work order: <b>{', '.join(a.app_id for a in out[:4])}, …</b> Best grades first, ties in arrival order, "
       f"in Θ(n + k) time (n = {n} items, {k + 1} counters) with <b>no key comparisons</b>.",
       phase="Done", title="Applications in work order", dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
