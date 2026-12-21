"""Animation trace for Euclid's algorithm, driven by the real implementation's hook.
Left: the payment streams and the running common cycle L. Right: a table with one row
per EUCLID(a, b) call: a, b and a mod b (which becomes b of the next row)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from euclid import Stats, common_cycle, euclid, load  # noqa: E402

streams = load(HERE.parent / "data" / "payment_cycles.csv")
cycles = [d for _, d in streams]
SX, SW, SH = 60, 330, 62
TX, CW, RH, HY = 480, 170, 56, 112
COLS = ["call", "a", "b", "a mod b"]


def sy(i):
    return 112 + i * (SH + 14)


def tx(c):
    return TX + c * (CW + 12)


def ty(r):
    return HY + 58 + r * (RH + 8)


s = Scene("Euclid's algorithm")
for i, (name, d) in enumerate(streams):
    s.box(f"s{i}", SX, sy(i), f"every {d} days", sub=name, w=SW, h=SH)
s.label("q1", TX + 360, 270, "lcm(" + ", ".join(map(str, cycles)) + ") = ?", size=40, anchor="middle", weight=800, style="blue")
s.label("q2", TX + 360, 320, "the first day, after day 0, when every stream pays again", size=19, anchor="middle")
s.step(f"Finance runs <b>{len(streams)} recurring payment streams</b>. Cash planning wants to know: "
       f"how often do all of them fall on the <b>same day</b>?",
       phase="Problem", title="When do all payment cycles line up?", dur=3.4, still=True)

s.remove("q1", "q2")
s.box("L", SX, sy(len(streams)) + 20, f"L = {cycles[0]} days", sub="common cycle so far", w=SW, h=SH, style="blue")
s.set("s0", style="blue")
for c, name in enumerate(COLS):
    s.box(f"h{c}", tx(c), HY, name, w=CW, h=46, style="blue")
for r in range(4):
    for c in range(4):
        s.box(f"r{r}c{c}", tx(c), ty(r), "", w=CW, h=RH, style="muted")
        s.hide(f"r{r}c{c}")
s.step("Two cycles line up every lcm(a, b) = a / gcd(a, b) × b days. Fold the streams in one by one: "
       "<b>L = lcm(L, next cycle)</b>, with the gcd from EUCLID on the right.",
       phase="Plan", title="Fold: L = lcm(L, cycle), gcd by EUCLID", dur=3.2)

st = Stats()
state = {"row": 0, "fold": 0}


def clear_table():
    for r in range(4):
        for c in range(4):
            s.set(f"r{r}c{c}", text="", style="muted")
            s.hide(f"r{r}c{c}")
    state["row"] = 0


def hook(event, a, b, depth):
    r, f = state["row"], state["fold"]
    state["row"] += 1
    for rr in range(r):
        for c in range(4):
            s.set(f"r{rr}c{c}", style="default")
    s.set(f"r{r}c0", text=f"#{r + 1}")
    s.set(f"r{r}c1", text=str(a))
    s.set(f"r{r}c2", text=str(b))
    s.set(f"r{r}c3", text=str(a % b) if b else "stop")
    for c in range(4):
        s.set(f"r{r}c{c}", style="active")
        s.show(f"r{r}c{c}")
    if r > 0:
        s.set(f"r{r - 1}c2", style="blue")
        s.set(f"r{r - 1}c3", style="blue")
    s.count(calls=st.calls, mods=st.mods + (event == "call"))
    if f == 2:
        return                                   # last fold: shown all at once below
    if event == "base":
        s.set(f"r{r}c1", style="done")
        cap = f"b = 0, so EUCLID stops and returns a: <b>gcd = {a}</b>."
    elif r == 0 and a < b:
        cap = (f"EUCLID({a}, {b}): since {a} &lt; {b}, {a} mod {b} = {a}. The first call just swaps the two numbers.")
    elif r == 0:
        cap = f"EUCLID({a}, {b}): any common divisor of {a} and {b} also divides {a} mod {b} = <b>{a % b}</b>."
    else:
        cap = (f"Shift left: the old b and remainder become the new a and b. EUCLID({a}, {b}), and "
               f"{a} mod {b} = <b>{a % b}</b>: the numbers shrink fast.")
    s.step(cap, phase=f"Fold {f + 1}", title=f"gcd({state['L']}, {cycles[f + 1]}) by EUCLID",
           dur=2.8 if f == 0 else 2.0, still=(f == 0 and r == 2))


L = cycles[0]
for f, c in enumerate(cycles[1:]):
    state["fold"], state["L"] = f, L
    clear_table()
    s.set(f"s{f + 1}", style="active")
    g = euclid(L, c, st, hook)
    new = L // g * c
    if f == 2:
        s.step(f"Last stream: EUCLID({L}, {c}) runs through {state['row']} calls, {L} → {c} → {L % c} → {c % (L % c)} → 0, "
               f"and returns <b>gcd = {g}</b>.", phase=f"Fold {f + 1}", title=f"gcd({L}, {c}) by EUCLID", dur=3.0)
    s.set(f"s{f + 1}", style="blue")
    s.set("L", text=f"L = {new} days", style="chosen")
    s.count(calls=st.calls, mods=st.mods)
    s.step(f"lcm({L}, {c}) = {L} / {g} × {c} = <b>{new} days</b>. Dividing by the gcd first keeps the product small.",
           phase=f"Fold {f + 1}", title=f"New common cycle: {new} days", dur=2.6, still=(f == 1))
    s.set("L", style="blue")
    L = new

total, _ = common_cycle(cycles)
assert total == L
clear_table()
for i in range(len(streams)):
    s.set(f"s{i}", style="done")
s.set("L", style="done")
for c in range(4):
    s.hide(f"h{c}")
s.label("ans1", TX + 360, 260, f"{L} days", size=64, anchor="middle", weight=800, style="done")
s.label("ans2", TX + 360, 310, f"≈ {L / 365:.1f} years between full alignments", size=22, anchor="middle", weight=600)
s.label("ans3", TX + 360, 350, f"{L} = " + " = ".join(f"{d} × {L // d}" for d in cycles), size=18, anchor="middle")
s.count(calls=st.calls, mods=st.mods)
s.step(f"All {len(streams)} streams coincide every <b>{L} days</b>. Three gcds took only <b>{st.mods} mod operations</b>: "
       f"Euclid needs O(lg b) steps, never a search over divisors.",
       phase="Done", title="All payment cycles line up", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
