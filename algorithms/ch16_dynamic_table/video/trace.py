"""Animation trace for dynamic tables, driven by the real TABLE-INSERT / TABLE-DELETE hook.
Top: the allocated array (dashed slots) holding pending transfers; when it is resized the new array
appears below and the items are copied into it. Bottom: actual (orange) and amortized (blue) cost bars."""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from dynamic_table import DynamicTable, load  # noqa: E402

ops = load(HERE.parent / "data" / "transfers.csv")
amount = {tid: a for op, tid, a in ops if op == "insert"}
n = len(ops)
s = Scene("Dynamic tables")
SW, SG, Y1, Y2 = 66, 8, 140, 250          # slot width/gap, current row y, new row y
X0, CW, GAP = 65, 62, 6                    # bar columns
BASE, UNIT = 545, 13
t = DynamicTable()
row = {"gen": 0, "size": 0}


def fmt(q):
    q = Fraction(q)
    return str(q.numerator) if q.denominator == 1 else f"{float(q):.1f}"


def slot_x(size, i):
    return row_x(size, i, SW, SG)


def make_row(gen, size, y, style):
    for i in range(size):
        s.rect(f"s{gen}_{i}", slot_x(size, i), y, SW, 56, style=style)


def move_row(gen, size, y, style=None):
    for i in range(size):
        s.set(f"s{gen}_{i}", y=y, **({"style": style} if style else {}))


def drop_row(gen, size):
    s.remove(*[f"s{gen}_{i}" for i in range(size)])


def items_to(size, y, style=None):
    for i in range(t.num):
        x = t.table[i]
        if x is not None:
            s.set(f"it_{x}", x=slot_x(size, i), y=y, **({"style": style} if style else {}))


def panel():
    a = t.load_factor() if t.size else None
    s.set("rowlab", text=f"table: size {t.size}, num {t.num}" + (f", α = {t.num}/{t.size} = {float(a):.2f}" if a is not None else ""))
    if t.size == 0 or 2 * t.num >= t.size:
        s.set("phi", text=f"α ≥ 1/2:  Φ = 2·num − size = 2·{t.num} − {t.size} = {fmt(t.potential())}")
    else:
        s.set("phi", text=f"α < 1/2:  Φ = size/2 − num = {t.size}/2 − {t.num} = {fmt(t.potential())}")


def counters(k):
    s.count(operations=k, actual_total=t.total_actual(), amortized_total=fmt(t.total_amortized()), Φ=fmt(t.potential()))


s.label("rowlab", 640, Y1 - 14, "table: empty (size 0)", size=15, anchor="middle", weight=700, style="blue")
s.label("newlab", 640, Y2 - 14, "", size=15, anchor="middle", weight=700, style="red")
s.label("phi", 640, 352, "", size=18, anchor="middle", weight=700)
for j, (op, tid, a) in enumerate(ops):
    s.label(f"op{j}", X0 + j * (CW + GAP) + CW / 2, 566, ("+" if op == "insert" else "−") + tid, size=12,
            anchor="middle", style="muted", weight=700)
s.box("axis", X0 - 6, BASE, "", w=n * (CW + GAP), h=3, style="muted")
ins_ids = [tid for op, tid, _ in ops if op == "insert"]
for k, tid in enumerate(ins_ids):
    s.box(f"q{k}", row_x(len(ins_ids), k, 100, 12), 220, tid, sub=f"RM{amount[tid]:,}", w=100, h=60)
s.label("q_t", 640, 205, "arriving this morning", size=15, anchor="middle", weight=700, style="muted")
s.label("q_d", 640, 330, "settled later, in this order:  " + "  ".join(tid for op, tid, _ in ops if op == "delete"),
        size=17, anchor="middle", weight=600)
counters(0)
s.step("A bank buffers pending instant transfers in an array. <b>9 arrive</b> in the morning and <b>8 are settled</b> "
       "later. The array must grow and shrink, but copying is expensive: how much work in total?",
       phase="Problem", title="A growing and shrinking transfer buffer", dur=3.8, still=True)
s.remove(*[f"q{k}" for k in range(len(ins_ids))], "q_t", "q_d")
s.label("r1", 640, 200, "Full?  Allocate 2 × size and copy every item  (TABLE-INSERT).", size=19, anchor="middle", weight=700, style="blue")
s.label("r2", 640, 240, "α = num/size below 1/4?  Allocate size/2 and copy  (TABLE-DELETE).", size=19, anchor="middle", weight=700, style="red")
s.label("r3", 640, 290, "So α stays between 1/4 and 1, and each copy is paid by cheap operations before it.",
        size=17, anchor="middle")
s.box("lgA", 340, 386, "", w=22, h=22, style="chosen")
s.label("lgAt", 370, 403, "actual cost (1 + items copied)", size=15, weight=600)
s.box("lgB", 640, 386, "", w=22, h=22, style="blue")
s.label("lgBt", 670, 403, "amortized = actual + ΔΦ (≤ 3 insert, ≤ 2 delete)", size=15, weight=600)
s.step("Two rules. Shrinking at 1/4 instead of 1/2 leaves slack, so an insert-delete pair at the boundary cannot "
       "trigger a copy every time.", phase="Plan", title="Double when full, halve at one quarter", dur=4.2)
s.remove("r1", "r2", "r3")

cur = {"j": 0, "pending": None}


def bar(id, x, cost, style):
    v = float(cost)
    h = max(6, v * UNIT)
    s.box(id, x, BASE - h, fmt(cost) if v > 0 else "", w=26, h=h, style=style)
    if v < 0:
        s.label(id + "t", x + 13, BASE - 12, fmt(cost), size=14, anchor="middle", style=style, weight=800)


def hook(event, info):
    j = cur["j"]
    op, tid, a = ops[j]
    if event == "resize":
        old, new = info["old"], info["new"]
        if old == 0:                                   # first allocation: just one slot
            make_row(row["gen"], 1, Y1, "blue")
            row["size"] = 1
            return
        s.set(f"op{j}", style="active")
        if j:
            s.set(f"op{j - 1}", style="muted")
        panel()
        if op == "delete":                             # show the elementary deletion first
            s.set(f"it_{tid}", y=Y1 + 70, style="red")
            s.remove(f"it_{tid}")
            items_to(old, Y1)
            s.count(operations=j + 1)
            s.step(f"Transfer <b>{tid}</b> settles: remove it. Now only <b>{t.num} of {old}</b> slots are used, "
                   f"α = {t.num}/{old} &lt; 1/4: too much idle memory.", phase=f"Op {j + 1}: delete",
                   title=f"TABLE-DELETE {tid}", dur=2.4)
        g = row["gen"] + 1
        make_row(g, new, Y2, "red" if new < old else "blue")
        s.set("newlab", text=f"new table: size {new}")
        items_to(new, Y2, style="chosen")
        verb = "is full" if op == "insert" else "is too empty"
        s.step(f"The size-{old} table {verb}: allocate a size-<b>{new}</b> table and <b>copy all {t.num} items</b>. "
               f"This one operation costs {t.num + 1}." + (" The potential Φ banked earlier pays for it." if new > 2 else ""),
               phase=f"Op {j + 1}: {'expand' if new > old else 'contract'}",
               title=f"TABLE-{op.upper()} {tid}: {'double' if new > old else 'halve'} {old} → {new}", dur=2.8,
               still=(new == 16 or (new < old and new == 8)))
        cur["pending"] = (g, old, new)
        return
    rec = info
    x = X0 + j * (CW + GAP)
    pend = cur.pop("pending", None)
    cur["pending"] = None
    if pend:
        g, old, new = pend
        drop_row(row["gen"], old)
        move_row(g, new, Y1, "blue")
        row["gen"], row["size"] = g, new
        s.set("newlab", text="")
    if op == "insert":
        k = t.table.index(tid)
        if f"it_{tid}" not in s.el:
            s.box(f"it_{tid}", slot_x(t.size, k), Y1, tid, sub=f"RM{a:,}", w=SW, h=56, style="chosen")
        items_to(t.size, Y1, style="default")
        s.set(f"it_{tid}", style="chosen")
    else:
        if f"it_{tid}" in s.el and not s.el[f"it_{tid}"].get("_drop"):
            s.set(f"it_{tid}", y=Y1 + 70, style="red")
            s.remove(f"it_{tid}")
        items_to(t.size, Y1, style="default")
    s.set(f"op{j}", style="active")
    if j:
        s.set(f"op{j - 1}", style="muted")
    bar(f"a{j}", x + 3, rec.actual, "chosen")
    bar(f"m{j}", x + 33, rec.amortized, "blue")
    panel()
    counters(j + 1)
    if pend:
        cap = (f"The new size-{t.size} table replaces the old one. Actual cost <b>{rec.actual}</b>, but Φ "
               f"{'dropped' if rec.amortized < rec.actual else 'changed'}, so the amortized cost is only "
               f"<b>{fmt(rec.amortized)}</b>.")
        if op == "insert":
            cap = f"Insert <b>{tid}</b> into the new size-{t.size} table. " + cap.split(". ", 1)[1]
        dur = 2.6
    elif op == "insert":
        cap = (f"Transfer <b>{tid}</b> (RM{a:,}) arrives: a free slot, cost 1. Amortized {fmt(rec.amortized)}: "
               f"the extra goes into Φ for the next expansion.")
        dur = 1.6 if j > 0 else 2.4
        if j == 0:
            cap = (f"Transfer <b>{tid}</b> (RM{a:,}) arrives: allocate a 1-slot table and insert it, cost 1. "
                   f"Amortized {fmt(rec.amortized)}: the extra 1 is stored as potential Φ.")
    else:
        cap = (f"<b>{tid}</b> settles: the last item fills its slot, cost 1. α = {t.num}/{t.size} is still ≥ 1/4, "
               f"so no copy.")
        if rec.amortized < 0:
            cap += f" α fell to 1/2, so Φ drops to 0: amortized cost <b>{fmt(rec.amortized)}</b>."
        dur = 1.6
    s.step(cap, phase=f"Op {j + 1}: {op}", title=f"TABLE-{op.upper()} {tid}", dur=dur)
    if op == "insert":
        s.set(f"it_{tid}", style="default")
    cur["j"] += 1


t.on_step = hook
for op, tid, a in ops:
    t.insert(tid) if op == "insert" else t.delete(tid)
s.set(f"op{n - 1}", style="muted")
ins = sum(op == "insert" for op, _, _ in ops)
s.set("phi", text=f"Σ actual = {t.total_actual()}  ≤  3 × {ins} inserts + 2 × {n - ins} deletes = "
      f"{3 * ins + 2 * (n - ins)}", style="done")
s.step(f"17 operations cost <b>{t.total_actual()}</b> in total, though single resizes cost up to "
       f"{max(r.actual for r in t.history)}. The buffer peaked at 16 slots and shrank to {t.size} for the "
       f"one transfer left, {t.items()[0]}.", phase="Done", title="O(1) amortized, memory within 4× of use",
       dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
