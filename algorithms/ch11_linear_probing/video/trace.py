"""Animation trace for linear probing with LINEAR-PROBING-HASH-DELETE, driven by the implementation's hooks."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from linear_probing import LinearProbingTable, Stats, load, run  # noqa: E402

ops = load(HERE.parent / "data" / "payments.csv")
M, W, H, Y, HOVER = 11, 96, 58, 370, 250
s = Scene("Linear probing with deletion")
st = Stats()
table = LinearProbingTable(M, stats=st)


def sx(q):
    return row_x(M, q, W, 10)


for q in range(M):
    s.box(f"S{q}", sx(q), Y, "", w=W, h=H, style="muted", tag=f"slot {q}")
s.label("rule", 640, 140, "h(k, i) = (k mod 11 + i) mod 11  —  probe the next slot until an empty one", size=18,
        weight=700, style="blue", anchor="middle")
s.step("A payment gateway caches recent <b>transaction IDs</b> to reject duplicate submissions. The cache is an "
       "11-slot array using <b>linear probing</b>: on a collision, try the next slot.", phase="Problem",
       title="Duplicate-payment cache", dur=3.6, still=True)

at = {}                       # slot -> key whose box sits there
cur = {"op": None, "n": 0}
VERB = {"insert": "Cache", "search": "Check", "delete": "Expire"}


def revive(i):
    s.el[i].pop("_drop", None)
    s.el[i]["o"] = 1


def counters():
    s.count(cached=table.n, probes=st.probes, moves=st.moves)


def clear_marks():
    for pid in ("p", "pq", "pq2", "qry", "gl"):
        if pid in s.el:
            s.remove(pid)
    for q in range(M):
        s.set(f"S{q}", style="muted")
    for k in at.values():
        s.set(f"K{k}", style="default")


def on_op(op, k):
    clear_marks()
    cur["op"], cur["k"] = op, k
    cur["n"] += 1


def title():
    return f"{VERB[cur['op']]} transaction {cur['k']}"


def hook(event, k, i, q, info):
    n, op = cur["n"], cur["op"]
    phase = {"insert": "Insert", "search": "Search", "delete": "Delete"}[op]
    if event == "probe_insert":
        kid = f"K{k}"
        if info:                                      # free slot: drop the key in
            if kid not in s.el:
                s.box(kid, sx(q), Y, str(k), sub=f"home {table.h1(k)}", w=W, h=H, style="chosen")
            s.set(kid, x=sx(q), y=Y, style="chosen")
            at[q] = k
            s.pointer("p", f"S{q}", f"i={i}", side="top")
            revive("p")
            counters()
            cap = (f"Home slot <b>{q}</b> (= {k} mod 11) is empty: store the ID there." if i == 0 else
                   f"Slot <b>{q}</b> is empty: store it after <b>{i + 1} probes</b>. Keys pile up in runs of "
                   f"occupied slots (<i>primary clustering</i>).")
            s.step(cap, phase=phase, title=title(), dur=1.4 if i == 0 and n > 2 else 2.4, still=(n == 5))
            s.set(kid, style="default")
        else:
            if kid not in s.el:
                s.box(kid, sx(q), HOVER, str(k), sub=f"home {table.h1(k)}", w=W, h=H, style="active")
            s.set(kid, x=sx(q), y=HOVER)
            s.set(f"S{q}", style="active")
            s.remove("p")
            counters()
            s.step(f"Probe i = {i}: slot <b>{q}</b> is taken by {at[q]}. Try the next slot.",
                   phase=phase, title=title(), dur=1.8 if n <= 5 else 1.3)
            s.set(f"S{q}", style="muted")
    elif event == "probe_search":
        s.box("qry", sx(q), HOVER, str(k), sub=("look up" if op == "search" else "to expire"), w=W, h=H, style="blue")
        revive("qry")
        s.set("qry", x=sx(q))
        counters()
        if info == "hit":
            s.set(f"K{k}", style="done")
            s.step(f"Probe i = {i}: slot <b>{q}</b> holds {k}: " +
                   ("<b>duplicate detected</b>, the gateway rejects the resubmission." if op == "search" else "found it."),
                   phase=phase, title=title(), dur=2.2)
        elif info == "nil":
            s.set(f"S{q}", style="red")
            s.step(f"Probe i = {i}: slot <b>{q}</b> is empty, so {k} is <b>not cached</b>" +
                   (" (it expired earlier): accept the payment." if op == "search" else ": nothing to expire."),
                   phase=phase, title=title(), dur=2.4)
        else:
            s.set(f"S{q}", style="active")
            s.step(f"Probe i = {i}: slot <b>{q}</b> holds {at[q]}, keep going.", phase=phase, title=title(),
                   dur=1.6 if n < 12 else 1.1)
            s.set(f"S{q}", style="muted")
    elif event == "hole":
        if q in at:
            old = at.pop(q)
            s.remove(f"K{old}")
            if "qry" in s.el:
                s.remove("qry")
        s.set(f"S{q}", style="red")
        s.pointer("pq", f"S{q}", "hole q", side="top", style="red")
        revive("pq")
        counters()
        if n in (9, 10) and info is None and cur.get("first_hole") != n:
            cur["first_hole"] = n
            s.step(f"LINEAR-PROBING-HASH-DELETE: empty slot <b>{q}</b>. Keys further along the run may have probed "
                   f"past it, so scan forward and pull such keys back.", phase=phase, title=title(), dur=2.6)
    elif event == "scan":
        qq, hole, move, kk = i, q, info, k
        g1, g2 = table.g(kk, hole), table.g(kk, qq)
        s.set(f"K{kk}", style="active")
        s.pointer("pq2", f"K{kk}", "q′", side="top")
        revive("pq2")
        s.label("gl", 640, 205, f"key {kk}, home {table.h1(kk)}:   g(k′, q) = ({hole} − {table.h1(kk)}) mod 11 = {g1}"
                f"   ·   g(k′, q′) = ({qq} − {table.h1(kk)}) mod 11 = {g2}", size=16, weight=700,
                style="active", anchor="middle")
        revive("gl")
        if not move:
            counters()
            s.step(f"{kk}'s home slot {table.h1(kk)} comes after the hole, so a search for it never visits slot {hole} "
                   f"(g = {g1} is not < {g2}). Moving it would hide it <b>before its home</b>: it stays.",
                   phase=phase, title=title(), dur=3.2, still=(kk == 880336))
            s.set(f"K{kk}", style="default")
    elif event == "move":
        kk, qq, hole = k, i, q
        g1, g2 = table.g(kk, hole), table.g(kk, qq)
        at.pop(qq)
        at[hole] = kk
        s.set(f"K{kk}", x=sx(hole), style="chosen")
        s.set(f"S{hole}", style="muted")
        s.remove("pq")
        counters()
        s.step(f"g(k′, q) = {g1} < g(k′, q′) = {g2}: a search for {kk} probes slot {hole} first, so <b>move it back</b> "
               f"into the hole. Its old slot {qq} becomes the new hole.", phase=phase, title=title(), dur=3.0,
               still=(kk == 880412))
        s.set(f"K{kk}", style="default")
    elif event == "stop":
        counters()
        s.remove("pq2", "gl")
        s.set(f"S{q}", style="blue")
        s.step(f"Slot <b>{q}</b> is empty: the run ends here, so no later key can depend on the hole at slot {info}. "
               f"Done, and <b>no DELETED marker</b> was left behind.", phase=phase, title=title(), dur=2.8)


table.on_step = hook
res = run(ops, table, on_op=on_op)
clear_marks()
for k in at.values():
    s.set(f"K{k}", style="done")
counters()
s.step(f"6 IDs cached (α = 0.55). 14 requests took <b>{st.probes} probes</b>; deletions moved <b>{st.moves} keys</b> back "
       f"instead of leaving tombstones, so 880412 is now found in 1 probe instead of 3.", phase="Done",
       title="Cache after all requests", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
