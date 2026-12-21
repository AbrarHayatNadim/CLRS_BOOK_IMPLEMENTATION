"""Animation trace for the direct-address table, driven by the real implementation's hooks."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from direct_address import DirectAddressTable, Stats, load, run  # noqa: E402

ops = load(HERE.parent / "data" / "bookings.csv")
LO, HI = 1, 12
m, W, Y = HI - LO + 1, 86, 340
s = Scene("Direct-address table")
for q in range(m):
    s.box(f"T{q}", row_x(m, q, W), Y, "—", sub=f"seat {q + LO}", w=W, h=66, style="muted")
s.label("tl", 50, Y - 22, "T[1..12]: one slot per seat number", size=15, style="muted", weight=700)
s.step("A 12-seat express bus, KL to Penang. Every seat number 1–12 gets its <b>own slot</b> in array T, so the "
       "seat number itself is the address.", phase="Problem", title="Bus seat bookings by seat number", dur=3.4, still=True)

st = Stats()
cur = {"op": None, "n": 0, "step_i": 0}
VERB = {"book": "Book", "cancel": "Cancel", "find": "Find"}
STILL_AT = {6: True, 7: True}       # op numbers whose decisive step becomes a still


def on_op(op, seat, ref):
    cur["op"], cur["seat"], cur["ref"] = op, seat, ref
    cur["n"] += 1
    s.box("req", 640 - 120, 130, f"{VERB[op]} seat {seat}", sub=ref or ("cancellation" if op == "cancel" else "lookup"), w=240, h=70, style="blue")
    s.edge("arrow", "req", f"T{seat - LO}", directed=True, style="active")


def hook(event, k, q):
    sid, n, op = f"T{q}", cur["n"], cur["op"]
    s.count(operations=n, **{"slot accesses": st.accesses})
    phase = f"Request {n}"
    title = f"{VERB[op]} seat {k}" + (f" ({cur['ref']})" if cur["ref"] else "")
    if event == "search":
        x = table.T[q]
        s.set(sid, style="active")
        if op == "book" and x is not None:
            cap = f"Seat {k} already holds <b>{x.ref}</b>: reject {cur['ref']}. One slot read was enough to detect the double booking."
            s.set(sid, style="red")
            s.step(cap, phase=phase, title=title, dur=2.8, still=STILL_AT.get(n, False))
        elif op == "book":
            s.step(f"Jump straight to slot T[{k}]: it is empty (NIL), so seat {k} is free.", phase=phase, title=title, dur=1.6)
        elif op == "cancel" and x is None:
            s.set(sid, style="red")
            s.step(f"T[{k}] is NIL: nobody holds seat {k}, so there is <b>nothing to cancel</b>.", phase=phase, title=title, dur=2.4)
        elif op == "cancel":
            s.step(f"T[{k}] holds {x.ref}: found in one step.", phase=phase, title=title, dur=1.4)
        elif x is None:
            s.step(f"Look up seat {k}: T[{k}] is NIL, a <b>miss</b> answered in one slot read.", phase=phase, title=title, dur=2.2)
        else:
            s.step(f"Look up seat {k}: T[{k}] holds <b>{x.ref}</b>. No search through other bookings is needed.",
                   phase=phase, title=title, dur=2.4)
        s.set(sid, style="default" if table.T[q] is not None else "muted")
    elif event == "insert":
        s.set(sid, text=table.T[q].ref, style="chosen")
        s.step(f"DIRECT-ADDRESS-INSERT: write <b>{table.T[q].ref}</b> into T[{k}]. Θ(1), however many seats are booked.",
               phase=phase, title=title, dur=1.8, still=(n == 1))
        s.set(sid, style="default")
    elif event == "delete":
        s.set(sid, text="—", style="muted")
        s.step(f"DIRECT-ADDRESS-DELETE: set T[{k}] back to NIL. Seat {k} is free again for the next passenger.",
               phase=phase, title=title, dur=2.4, still=STILL_AT.get(n, False))


table = DirectAddressTable(LO, HI, stats=st, on_step=hook)
summ = run(ops, table, on_op=on_op)
s.remove("req", "arrow")
for q in range(m):
    if table.T[q] is not None:
        s.set(f"T{q}", style="done")
s.count(operations=len(ops), **{"slot accesses": st.accesses})
s.step(f"Seats 1, 3, 7, 8 and 12 are taken. <b>{len(ops)} requests, {st.accesses} slot accesses</b>: "
       f"at most two per request, independent of how full the bus is.", phase="Done", title="Seat map after all requests",
       dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
