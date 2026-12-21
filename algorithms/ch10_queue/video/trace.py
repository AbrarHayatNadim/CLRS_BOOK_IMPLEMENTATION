"""Animation trace for the circular-array queue, driven by the real desk replay's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from queue_array import SLOTS, load, run_desk  # noqa: E402

log = load(HERE.parent / "data" / "desk_log.csv")
QW, QY = 140, 230
s = Scene("Queue")
for k in range(SLOTS):
    s.box(f"Q{k}", row_x(SLOTS, k, QW), QY, "", w=QW, h=76, tag=f"Q[{k + 1}]")
s.label("qlab", row_x(SLOTS, 0, QW), QY - 52, f"circular array Q, {SLOTS} slots (holds at most {SLOTS - 1} tickets)",
        size=15, weight=700)
s.edge("wrap", f"Q{SLOTS - 1}", "Q0", label="wraps to Q[1]", directed=True, style="muted", bend=-270)
s.label("slab", 70, 520, "served:", size=15, weight=700)
s.pointer("head", "Q0", "head", side="top", style="blue")
s.pointer("tail", "Q0", "tail", side="bottom", style="active")
s.count(waiting=0, served=0, rejected=0)
s.step("A bank's support desk takes tickets <b>first come, first served</b>. The queue lives in a fixed 6-slot "
       "circular buffer. Replay the morning's 16 events.", phase="Problem", title="Support desk: first come, first served",
       dur=3.6, still=True)
s.step("<i>head</i> marks the next ticket to serve; <i>tail</i> marks the next free slot. Both only move right, "
       "and wrap from Q[6] back to Q[1]. head = tail means empty.", phase="Plan", title="Two indices chase each other",
       dur=3.4)

served, rejected = [], []
cnt = {"ev": 0}


def draw(q):
    for k in range(SLOTS):
        x = q.Q[k]
        s.set(f"Q{k}", text=x[0] if x else "", sub=f"since {x[1] // 60:02d}:{x[1] % 60:02d}" if x else None,
              style="blue" if x else "default")
    s.pointer("head", f"Q{q.head}", "head", side="top", style="blue")
    s.pointer("tail", f"Q{q.tail}", "tail", side="bottom", style="active")
    s.count(waiting=len(q), served=len(served), rejected=len(rejected))


def hook(ev, row, q, ticket):
    cnt["ev"] += 1
    t = row["time"]
    draw(q)
    if ev == "enqueue":
        slot = (q.tail - 1) % SLOTS
        s.set(f"Q{slot}", style="chosen")
        wrapped = q.tail == 0
        if wrapped:
            s.set("wrap", style="active")
        cap = (f"{t} <b>{ticket}</b> arrives: ENQUEUE writes it at Q[{slot + 1}] and tail "
               + ("<b>wraps</b> back to Q[1], the slot T101 freed." if wrapped else f"moves on to Q[{q.tail + 1}]."))
        s.step(cap, phase=f"Event {cnt['ev']}", title=f"{t} ticket {ticket} arrives", dur=2.4,
               still=wrapped)
        s.set("wrap", style="muted")
    elif ev == "overflow":
        s.box(f"rej_{ticket}", 1060, 120, ticket, sub="rejected", w=120, h=60, style="red")
        rejected.append(ticket)
        s.count(rejected=len(rejected))
        s.step(f"{t} <b>{ticket}</b> arrives but head = tail + 1: the queue is <b>full</b> (5 of 6 slots; one stays empty). "
               f"ENQUEUE would overflow, so the customer is asked to call back.", phase=f"Event {cnt['ev']}",
               title=f"{t} queue full: overflow", dur=3.4, still=True)
        s.remove(f"rej_{ticket}")
    elif ev == "dequeue":
        served.append(ticket)
        k = len(served) - 1
        s.box(f"sv_{ticket}", 150 + k * 112, 488, ticket, w=100, h=52, style="done")
        s.count(served=len(served))
        s.step(f"{t} an agent is free: DEQUEUE takes <b>{ticket}</b>, the oldest ticket, from the head"
               + (" and head <b>wraps</b> to Q[1]." if q.head == 0 else f"; head moves to Q[{q.head + 1}]."),
               phase=f"Event {cnt['ev']}", title=f"{t} serve the oldest ticket", dur=2.2)
    elif ev == "underflow":
        s.step(f"{t} an agent asks for the next ticket, but head = tail: the queue is <b>empty</b>. DEQUEUE would "
               f"underflow, so the agent is told no one is waiting.", phase=f"Event {cnt['ev']}",
               title=f"{t} queue empty: underflow", dur=3.0)


rep, q = run_desk(log, SLOTS, on_step=hook)
s.step(f"Served in arrival order: {', '.join(rep.served)}. <b>{rep.rejected[0]}</b> was turned away when the buffer was full. "
       f"Average wait <b>{rep.avg_wait:.1f} min</b>; every operation was O(1).", phase="Done", title="Desk log replayed",
       dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
