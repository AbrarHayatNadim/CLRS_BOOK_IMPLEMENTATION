"""Animation trace for the multipop stack, driven by the real implementation's hook.
Left: the open-order stack with one credit per order. Right: actual (orange) and amortized (blue) cost bars."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from multipop_stack import MultipopStack, load  # noqa: E402

ops, ticker = load(HERE.parent / "data" / "session_orders.csv")
n = len(ops)
s = Scene("Multipop stack")
X0, CW, GAP = 330, 66, 8          # op tape / bar columns
BASE, UNIT = 530, 36              # bar baseline and pixels per unit of cost
SX, SW, SH = 60, 170, 50          # stack column


def col(i):
    return X0 + i * (CW + GAP)


def slot_y(j):
    return BASE - SH - j * (SH + 8)


for i, (op, order, k) in enumerate(ops):
    txt = {"push": "PUSH", "pop": "POP", "multipop": "MULTIPOP"}[op]
    sub = order if op == "push" else ("undo" if op == "pop" else f"k = {k}")
    s.box(f"op{i}", col(i), 100, txt, sub=sub, w=CW, h=56)
s.rect("stk", SX - 10, 268, 260, 272, style="blue", label="open orders (stack S)")
s.label("bt", SX + SW / 2, 560, "bottom", size=13, anchor="middle", style="muted")
s.count(actual_total=0, amortized_total=0, credits=0)
s.step("A broker's desk keeps the session's open orders on a stack. Clients add orders, <b>undo</b> the last one, "
       "or <b>cancel the last k</b> at once (MULTIPOP). Here are 12 requests.", phase="Problem",
       title="Cancel the last k orders", dur=3.4, still=True)

for k, (a, b) in enumerate([("Worst case per call", "One MULTIPOP can pop the whole stack: O(n). So n calls cost O(n²)?"),
                            ("Aggregate (16.1)", "No: each order is popped at most once, so pops ≤ pushes ≤ n."),
                            ("Accounting (16.2)", "Charge PUSH 2: 1 pays the push, 1 is stored on the order as credit."),
                            ("Potential (16.3)", "Φ = orders on the stack. PUSH: 1 + 1 = 2; POP: 1 − 1 = 0.")]):
    s.label(f"pl{k}a", 350, 270 + k * 62, a, size=18, weight=700, style="blue" if k else "red")
    s.label(f"pl{k}b", 350, 296 + k * 62, b, size=17)
s.step("A single cancel-all looks expensive. Amortized analysis shows the <b>average cost per request is O(1)</b>, "
       "three ways that give the same answer.", phase="Plan", title="Three ways to bound the total", dur=4.2)
s.remove(*[f"pl{k}{c}" for k in range(4) for c in "ab"])
s.box("lgA", 330, 205, "", w=22, h=22, style="chosen")
s.label("lgAt", 360, 222, "actual cost cᵢ", size=15, weight=600)
s.box("lgB", 520, 205, "", w=22, h=22, style="blue")
s.label("lgBt", 550, 222, "amortized cost ĉᵢ = cᵢ + ΔΦ  (PUSH 2, POP 0, MULTIPOP 0)", size=15, weight=600)
s.box("axis", X0 - 6, BASE, "", w=n * (CW + GAP) + 4, h=3, style="muted")
s.step("For each request we draw its <i>actual</i> cost next to its <i>amortized</i> charge. "
       "The difference is banked as credit on the orders in the stack.", dur=2.6)

stack_ids = []        # element ids of orders on the stack, bottom first
idx = {"i": 0}
st = MultipopStack()


def bar(id, x, cost, style):
    h = max(6, cost * UNIT)
    s.box(id, x, BASE - h, str(cost) if cost else "", w=27, h=h, style=style)


def hook(event, rec):
    i = idx["i"]
    idx["i"] += 1
    if i:
        s.set(f"op{i - 1}", style="done")
    s.set(f"op{i}", style="active")
    s.pointer("now", f"op{i}", "now", side="bottom")
    x = col(i)
    if rec.op == "push":
        o = rec.arg
        j = len(stack_ids)
        s.box(f"o_{o}", SX, slot_y(j), o, sub=f"{ticker[o]} order", w=SW, h=SH, style="chosen")
        s.box(f"c_{o}", SX + SW + 10, slot_y(j) + 8, "$1", sub=None, w=50, h=34, style="blue")
        stack_ids.append(o)
        for p in stack_ids[:-1]:
            s.set(f"o_{p}", style="default")
    else:
        for t, o in enumerate(rec.popped):
            stack_ids.remove(o)
            s.set(f"o_{o}", style="red")
            s.set(f"c_{o}", x=x + 36, y=BASE - 48 - t * 40, w=50, style="chosen")
        for p in stack_ids:
            s.set(f"o_{p}", style="default")
    bar(f"a{i}", x + 4, rec.actual, "chosen")
    bar(f"m{i}", x + 35, rec.amortized, "blue")
    s.count(actual_total=st.total_actual(), amortized_total=st.total_amortized(), credits=rec.size)
    tk = ticker.get(rec.arg, "")
    if rec.op == "push" and i == 0:
        cap = (f"New order <b>O1</b> ({tk}): PUSH costs 1. We charge <b>2</b>, and the spare 1 stays on the order "
               f"as a <i>credit</i> to pay for its removal later.")
    elif rec.op == "push":
        cap = f"PUSH <b>{rec.arg}</b> ({tk}): actual 1, charged 2. Credits banked: <b>{rec.size}</b>, one per open order."
    elif rec.op == "pop":
        cap = (f"Undo: POP removes <b>{rec.popped[0]}</b>. Actual cost 1, paid by the credit stored on that order, "
               f"so the amortized cost is <b>0</b>.")
    elif rec.arg <= rec.actual:
        cap = (f"The client cancels the last {rec.arg}: MULTIPOP pops <b>{', '.join(rec.popped)}</b>. Actual cost "
               f"<b>{rec.actual}</b>, but each pop spends its order's credit: amortized cost <b>0</b>.")
    else:
        cap = (f"End-of-day cancel-all: MULTIPOP(S, {rec.arg}), but only {rec.actual} orders are open, so it pops "
               f"min(s, k) = <b>{rec.actual}</b>. Again fully paid by stored credits.")
    s.step(cap, phase=f"Request {i + 1}", title=f"{rec.op.upper()}" + (f" {rec.arg}" if rec.op == "push" else
           (f"(S, {rec.arg})" if rec.op == "multipop" else "(S)")),
           dur=3.6 if rec.op != "push" or i == 0 else 1.6, still=(rec.op == "multipop"))
    if rec.popped:
        for o in rec.popped:
            s.set(f"o_{o}", x=SX - 30, style="muted")
            s.remove(f"o_{o}", f"c_{o}")
        s.step(f"The cancelled order{'s leave' if len(rec.popped) > 1 else ' leaves'} the stack and "
               f"{'their credits are' if len(rec.popped) > 1 else 'its credit is'} spent. "
               f"Credits left = open orders = <b>{rec.size}</b>.", dur=1.4)


st.on_step = hook
for op, order, k in ops:
    if op == "push":
        st.push(order)
    elif op == "pop":
        st.pop()
    else:
        st.multipop(k)
s.set(f"op{n - 1}", style="done")
s.remove("now")
pushes = sum(r.op == "push" for r in st.history)
s.label("sum1", X0, 268, f"Σ actual = {st.total_actual()}  ≤  Σ amortized = {st.total_amortized()}  ≤  2n = {2 * n}",
        size=20, weight=800, style="done")
s.label("sum2", X0, 298, f"{pushes} pushes + {st.total_actual() - pushes} pops; the {len(st.S)} credit left is on the "
        f"order still open.", size=16)
s.step(f"12 requests cost <b>{st.total_actual()}</b> units of work in total, never more than the amortized "
       f"<b>{st.total_amortized()}</b>: O(1) per request on average, even though one cancel-all cost "
       f"{max(r.actual for r in st.history)}.", phase="Done", title="O(1) amortized per request", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
