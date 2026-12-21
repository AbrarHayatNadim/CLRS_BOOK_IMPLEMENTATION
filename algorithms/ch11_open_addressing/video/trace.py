"""Animation trace for open addressing with double hashing, driven by the real implementation's hooks."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from open_addressing import DELETED, OpenAddressTable, Stats, load, run, string_key  # noqa: E402

ops = load(HERE.parent / "data" / "symbols.csv")
M, M2, W, Y = 13, 11, 80, 370
s = Scene("Open addressing (double hashing)")
st = Stats()
table = OpenAddressTable(M, M2, stats=st)


def sx(q):
    return row_x(M, q, W, 10)


for q in range(M):
    s.box(f"T{q}", sx(q), Y, "—", sub=str(q), w=W, h=60, style="muted")
s.label("tl", sx(0), Y + 130, "T[0..12]: every symbol lives inside the table itself (no lists)", size=14, style="muted", weight=700)
pending = [name for op, name, _ in ops if op == "insert"]
s.label("src", 640, 150, "payroll.src declares: " + ", ".join(pending[:9]), size=18, weight=700, anchor="middle")
s.step("A compiler reads a payroll script and must record every identifier (rate, hours, epf, socso, ...) in a "
       "<b>13-slot symbol table</b>, storing entries in the array itself.", phase="Problem",
       title="A compiler's symbol table", dur=3.6, still=True)
s.remove("src")

cur = {"op": None, "n": 0, "prev": None, "arcs": []}
VERB = {"insert": "Declare", "search": "Look up", "delete": "Remove"}


def base_style(q):
    x = table.T[q]
    if x is None:
        return "muted"
    return "red" if x is DELETED else "default"


def counters():
    s.count(symbols=table.n, **{"α": f"{table.n / M:.2f}", "probes": st.probes})


def cleanup():
    for a in cur["arcs"]:
        s.remove(a)
    cur["arcs"] = []
    for pid in ("ptr", "key", "hk"):
        if pid in s.el:
            s.remove(pid)
    for q in range(M):
        s.set(f"T{q}", style=base_style(q))


def on_op(op, name):
    cleanup()
    cur["op"], cur["name"] = op, name
    cur["n"] += 1
    cur["prev"] = None


def revive(i):
    s.el[i].pop("_drop", None)
    s.el[i]["o"] = 1


def show_probe(key, i, q):
    if i == 0:
        k = string_key(key)
        s.box("key", 640 - 90, 104, key, sub=VERB[cur["op"]].lower(), w=180, h=56, style="blue")
        revive("key")
        s.label("hk", 640, 205, f"k = {k:,}   ·   h1(k) = k mod 13 = {k % M}   ·   h2(k) = 1 + (k mod 11) = {1 + k % M2}",
                size=17, weight=700, style="blue", anchor="middle")
        revive("hk")
    prev = cur["prev"]
    if prev is not None:
        s.set(f"T{prev}", style=base_style(prev))
        dx = sx(q) - sx(prev)
        aid = f"arc{len(cur['arcs'])}"
        s.edge(aid, f"T{prev}", f"T{q}", label=f"i={i}", directed=True, style="active",
               bend=-(36 + 0.22 * abs(dx) + 22 * i) * (1 if dx > 0 else -1))
        revive(aid)
        cur["arcs"].append(aid)
    s.pointer("ptr", f"T{q}", f"i={i}", side="bottom")
    revive("ptr")
    cur["prev"] = q


def hook(event, key, i, q, info):
    n, op = cur["n"], cur["op"]
    title = f"{VERB[op]} {key}"
    phase = {"insert": "HASH-INSERT", "search": "HASH-SEARCH", "delete": "Delete"}[op]
    if event == "probe_insert":
        show_probe(key, i, q)
        if info:
            s.set(f"T{q}", text=key, style="chosen")
            counters()
            cap = (f"Probe i = {i}: slot <b>{q}</b> is free, store <i>{key}</i> there." if i == 0 else
                   f"Probe i = {i}: (h1 + {i}·h2) mod 13 = <b>{q}</b> is free. <i>{key}</i> needed <b>{i + 1} probes</b>.")
            if table.T[q] is DELETED:
                cap = f"Slot <b>0</b> holds a DELETED marker, which HASH-INSERT treats as free: the tombstone is reused."
            s.step(cap, phase=phase, title=title, dur=2.4 if (i > 0 or n <= 2) else 1.6, still=(n == 8))
        else:
            s.set(f"T{q}", style="active")
            counters()
            occupant = table.T[q][0]
            s.step(f"Probe i = {i}: slot <b>{q}</b> already holds <i>{occupant}</i>. Jump h2 = {table.h2(key)} slots "
                   f"(wrapping around) to the next probe.", phase=phase, title=title, dur=2.0 if n <= 6 else 1.5)
    elif event == "probe_search":
        show_probe(key, i, q)
        counters()
        if info == "hit":
            s.set(f"T{q}", style="done")
            note = " It walked <b>past the DELETED slot 0</b>, which is exactly why deletion leaves a marker." if n == 13 else ""
            s.step(f"Probe i = {i}: slot <b>{q}</b> holds <i>{key}</i>: found after {i + 1} probes.{note}",
                   phase=phase, title=title, dur=3.0 if note else 2.0, still=(n == 13))
        elif info == "nil":
            s.set(f"T{q}", style="red")
            s.step(f"Probe i = {i}: slot <b>{q}</b> is empty (NIL). Had <i>{key}</i> been inserted, it would be here, "
                   f"so the search stops: <b>not declared</b>.", phase=phase, title=title, dur=3.0, still=(n == 11))
        elif info == "deleted":
            s.set(f"T{q}", style="active")
            s.step(f"Probe i = {i}: slot <b>{q}</b> is DELETED, not NIL, so the search must <b>keep going</b>.",
                   phase=phase, title=title, dur=2.4)
        else:
            s.set(f"T{q}", style="active")
            s.step(f"Probe i = {i}: slot <b>{q}</b> holds <i>{table.T[q][0]}</i>, not <i>{key}</i>. Next probe.",
                   phase=phase, title=title, dur=1.5)
    elif event == "delete":
        s.set(f"T{q}", text="DEL", style="red")
        counters()
        s.step(f"Do not empty slot {q}: other keys (tax, eis, net) probed <i>through</i> it. Write the marker "
               f"<b>DELETED</b> instead.", phase=phase, title=title, dur=3.0)


table.on_step = hook
results = run(ops, table, on_op=on_op)
cleanup()
for q in range(M):
    if table.T[q] is not None and table.T[q] is not DELETED:
        s.set(f"T{q}", style="done")
counters()
s.step(f"9 symbols in 13 slots (<b>α = 0.69</b>). 14 requests took <b>{st.probes} probes</b>; the longest was 4. "
       f"Double hashing gives each key its own jump size, so colliding keys spread out.",
       phase="Done", title="Symbol table after compilation", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
