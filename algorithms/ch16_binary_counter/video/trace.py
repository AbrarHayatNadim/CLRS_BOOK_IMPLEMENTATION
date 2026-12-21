"""Animation trace for the binary counter, driven by the real INCREMENT's hook.
Top: the 6-bit flash register with one $1 credit on every 1 bit. Bottom: actual flips (orange) and
amortized charge (blue) per withdrawal."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from binary_counter import K, BinaryCounter, load  # noqa: E402

txns = load(HERE.parent / "data" / "atm_withdrawals.csv")
n = len(txns)
s = Scene("Binary counter")
BW, BY = 96, 150                         # bit boxes
X0, CW, GAP = 84, 62, 8                   # bar columns
BASE, UNIT = 545, 26


def bx(i):                                # A[i] is drawn at slot K-1-i (high-order bit on the left)
    return row_x(K, K - 1 - i, BW, 14, x0=300)


def wr(m):
    return f"{m} write" + ("" if m == 1 else "s")


def col(j):
    return X0 + j * (CW + GAP)


c = BinaryCounter(K)
for i in range(K):
    s.box(f"b{i}", bx(i), BY, "0", sub="0 writes", w=BW, h=80, tag=f"A[{i}]")
s.label("valt", 1020, 182, "value", size=15, style="muted", weight=700)
s.label("val", 1020, 222, "= 0", size=34, weight=800)
s.label("regt", 60, 182, "flash register", size=15, style="muted", weight=700)
s.label("regt2", 60, 204, "(6 bits, A[0] lowest)", size=14, style="muted")
for j, (t, amt) in enumerate(txns):
    s.label(f"tx{j}", col(j) + CW / 2, 566, t, size=12, anchor="middle", style="muted", weight=700)
s.count(withdrawals=0, bit_writes=0, credits=0)
s.step("An ATM numbers its withdrawals with a <b>6-bit counter in flash memory</b>. Every bit write wears the chip, "
       "so the bank asks: how many writes does one withdrawal cost?", phase="Problem",
       title="An ATM's transaction counter", dur=3.6, still=True)

plan = [("Worst case", "One INCREMENT can flip all k bits (011111 → 100000)."),
        ("Aggregate", "A[i] flips only every 2ⁱ-th time: n + n/2 + n/4 + … < 2n."),
        ("Accounting", "Charge 2: 1 sets a bit to 1, 1 stays on that bit as credit."),
        ("Potential", "Φ = number of 1 bits; every INCREMENT has amortized cost ≤ 2.")]
for k, (a, b) in enumerate(plan):
    s.label(f"pl{k}a", 120, 330 + k * 52, a, size=18, weight=700, style="red" if k == 0 else "blue")
    s.label(f"pl{k}b", 260, 330 + k * 52, b, size=17)
s.step("A long carry is expensive, but it can only happen after many cheap increments have <b>saved credit</b> "
       "on the 1 bits.", phase="Plan", title="Why the average is O(1)", dur=4.2)
s.remove(*[f"pl{k}{x}" for k in range(4) for x in "ab"])
s.box("lgA", 120, 318, "", w=22, h=22, style="chosen")
s.label("lgAt", 150, 335, "bit writes (actual cost)", size=15, weight=600)
s.box("lgB", 380, 318, "", w=22, h=22, style="blue")
s.label("lgBt", 410, 335, "amortized charge = actual + ΔΦ (≤ 2)", size=15, weight=600)
s.box("axis", X0 - 6, BASE, "", w=n * (CW + GAP) + 4, h=3, style="muted")
s.step("Each withdrawal calls INCREMENT once. Watch the actual writes against the fixed charge of 2.", dur=2.2)

ev = {"reset": [], "set": None}
cnt = {"j": 0}


def bar(id, x, cost, style):
    h = max(6, cost * UNIT)
    s.box(id, x, BASE - h, str(cost) if cost else "", w=27, h=h, style=style)


def hook(event, i):
    if event in ("reset", "set"):
        if event == "reset":
            ev["reset"].append(i)
        else:
            ev["set"] = i
        return
    cost, j = i, cnt["j"]
    cnt["j"] += 1
    resets, st = ev["reset"], ev["set"]
    ev["reset"], ev["set"] = [], None
    x = col(j)
    t, amt = txns[j]
    s.set(f"tx{j}", style="active")
    if j:
        s.set(f"tx{j - 1}", style="muted")
    for i2 in range(K):
        s.set(f"b{i2}", style="default")
    big = len(resets) >= 2
    if big:      # first show the carry and which credits pay for it
        for r in resets:
            s.set(f"b{r}", style="red")
            s.set(f"cr{r}", style="chosen")
        s.set(f"b{st}", style="active")
        s.count(withdrawals=j + 1, bit_writes=sum(c.costs[:-1]), credits=sum(c.A) + len(resets) - 1)
        s.step(f"{t} (RM{amt}): the low {len(resets)} bits are all 1, so the carry ripples: <b>{len(resets)} resets + "
               f"1 set = {cost} writes</b>. Each 1 bit carries a $1 credit that pays for its reset.",
               phase=f"Withdrawal {j + 1}", title=f"INCREMENT: a long carry", dur=3.2, still=(j + 1 in (8, 16)))
    for r in resets:
        s.set(f"b{r}", text="0", sub=wr(c.flips_per_bit[r]), style="red" if not big else "muted")
        if f"cr{r}" in s.el:
            s.set(f"cr{r}", x=x + 2, y=BASE - 40 - resets.index(r) * 6, w=27, h=30, style="chosen")
            s.remove(f"cr{r}")
    if st is not None:
        s.set(f"b{st}", text="1", sub=wr(c.flips_per_bit[st]), style="chosen")
        s.box(f"cr{st}", bx(st) + BW / 2 - 25, 106, "$1", w=50, h=32, style="blue")
    bar(f"a{j}", x + 2, cost, "chosen")
    bar(f"m{j}", x + 33, c.amortized[-1], "blue")
    s.set("val", text=f"= {c.value()}")
    s.count(withdrawals=j + 1, bit_writes=sum(c.costs), credits=c.ones())
    if big:
        cap = (f"Counter now <b>{c.bits()}</b>. Credits spent: {len(resets)}; one new credit sits on A[{st}]. "
               f"Amortized cost {cost} + ({1 - len(resets)}) = <b>{c.amortized[-1]}</b>.")
        s.step(cap, dur=1.8)
    else:
        what = (f"A[0] is 0, so INCREMENT just sets it: <b>1 write</b>." if not resets else
                f"Reset A[0], set A[1]: <b>2 writes</b>, the reset paid by A[0]'s credit.")
        s.step(f"{t} (RM{amt}): {what} Counter = {c.bits()}.", phase=f"Withdrawal {j + 1}",
               title="INCREMENT", dur=2.4 if j < 2 else 1.3)


c.on_step = hook
for _ in txns:
    c.increment()
s.set(f"tx{n - 1}", style="muted")
for i in range(K):
    s.set(f"b{i}", style="done" if c.flips_per_bit[i] else "muted")
s.label("sum1", 640, 290, f"{n} withdrawals: {sum(c.costs)} writes < 2n = {2 * n}   "
        f"(16 + 8 + 4 + 2 + 1 = 31)", size=20, weight=800, style="done", anchor="middle")
s.remove("lgA", "lgAt", "lgB", "lgBt")
s.step(f"<b>{sum(c.costs)} bit writes for {n} withdrawals</b>: under 2 per withdrawal, though one carry cost "
       f"{max(c.costs)}. A[i] was written only n/2ⁱ times: the low bit wears fastest.", phase="Done",
       title="Under 2 writes per withdrawal", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
