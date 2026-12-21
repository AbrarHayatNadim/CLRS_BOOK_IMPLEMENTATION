"""Animation trace for radix sort, driven by the real implementation's hook.
Each pass is drawn as a stable distribution into 10 digit columns, then collected
back in the order the real counting-sort pass produced."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from radix_sort import DIGITS, digit, load, radix_sort  # noqa: E402

cheques = load(HERE.parent / "data" / "cheques.csv")
n = len(cheques)
RW, RH, RY = 124, 64, 118                 # row of cheques
BW, BH, BY0, BGAP = 100, 50, 300, 58      # bucket cards
NAMES = ["ones", "tens", "hundreds"]
passes = []
out = radix_sort(cheques, DIGITS, key=lambda c: c.branch, on_step=lambda i, a: passes.append(a))


def bx(b):
    return row_x(10, b, BW)


def eid(c):
    return f"q{c.cheque_id}"


def to_row(order, i=None, y=RY):
    for slot, c in enumerate(order):
        sub = c.cheque_id if i is None else f"{c.cheque_id} · {NAMES[i]} {digit(c.branch, i)}"
        s.set(eid(c), x=row_x(n, slot, RW), y=y, w=RW, h=RH, sub=sub)


s = Scene("Radix sort")
for b in range(10):
    s.rect(f"col{b}", bx(b) - 4, BY0 - 34, BW + 8, 4 * BGAP + 26, style="muted", label=str(b))
s.hide(*[f"col{b}" for b in range(10)])
for slot, c in enumerate(cheques):
    s.box(eid(c), row_x(n, slot, RW), RY, f"{c.branch:03d}", sub=c.cheque_id, w=RW, h=RH)
s.step("A clearing centre must bundle 8 deposited cheques by the paying branch's <b>3-digit code</b>, so each "
       "branch's cheques travel together. Two cheques (CQ2, CQ8) share branch 132.",
       phase="Problem", title="Bundle cheques by branch code", dur=3.4, still=True)
s.show(*[f"col{b}" for b in range(10)])
s.step("Radix sort does one <b>stable</b> pass per digit, starting with the <i>least</i> significant. "
       "Each pass is a counting sort on a single digit, 0 to 9.",
       phase="Plan", title="RADIX-SORT: least significant digit first", dur=3.0)

order = list(cheques)
for i, after in enumerate(passes):
    to_row(order, i)
    for c in order:
        s.set(eid(c), style="active")
    s.step(f"Pass {i + 1}: look only at the <b>{NAMES[i]} digit</b> of each code"
           + (" and ignore the rest." if i == 0 else ", keeping the order the last pass produced."),
           phase=f"Pass {i + 1}: {NAMES[i]}", title=f"Stable sort on the {NAMES[i]} digit", dur=2.2)
    fill = [0] * 10
    for k, c in enumerate(order):
        dv = digit(c.branch, i)
        s.set(eid(c), x=bx(dv), y=BY0 + fill[dv] * BGAP, w=BW, h=BH, style="blue")
        fill[dv] += 1
        if i == 0 and k < 5:
            s.step(f"{c.cheque_id} ({c.branch:03d}) has {NAMES[i]} digit <b>{dv}</b>: it joins column {dv}"
                   + (", below the cheques already there, so arrival order is kept." if fill[dv] > 1 else "."),
                   dur=1.6)
    busiest = max(range(10), key=lambda b: fill[b])
    s.step("All cheques sit in their digit's column, each column in the order the cheques came in: that is what "
           f"<b>stable</b> means. Column {busiest} holds {fill[busiest]}." if i else
           "The rest follow. CQ2 and CQ8 (both ending in 2) share column 2 in their incoming order: the pass is <b>stable</b>.",
           dur=2.8, still=(i == 0))
    to_row(after, i)
    for c in after:
        s.set(eid(c), style="default")
    s.step(f"Read the columns 0 to 9, top to bottom: <b>{' '.join(f'{c.branch:03d}' for c in after)}</b>. "
           + ("Now ordered by the last digit." if i == 0 else
              "Ordered by the last two digits, because ties on the tens digit kept the ones-digit order." if i == 1 else
              "Fully sorted."), dur=3.0, still=(i == 1))
    order = after

s.hide(*[f"col{b}" for b in range(10)])
to_row(out, y=290)
for c in out:
    s.set(eid(c), style="done")
s.step(f"Bundles: <b>129, 132 (CQ2, CQ8), 238, 503, 507, 861, 864</b>. {DIGITS} passes of Θ(n + 10) each: "
       f"Θ(d(n + b)) = {DIGITS * (n + 10)} digit operations, linear for fixed-length codes.",
       phase="Done", title="Cheques bundled by branch", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
