"""Animation trace for hashing with chaining, driven by the real implementation's hooks."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from chaining import ChainedHashTable, Stats, load, run, string_key  # noqa: E402

ops = load(HERE.parent / "data" / "customers.csv")
M = 7
SX, SW, H, Y0, DY = 70, 70, 52, 162, 58          # slot column
CX, CW, CG = 240, 172, 34                          # chain boxes
s = Scene("Hashing with chaining")


def ys(j):
    return Y0 + j * DY


for j in range(M):
    s.box(f"slot{j}", SX, ys(j), str(j), w=SW, h=H, style="muted")
adds = [e for o, e, _ in ops if o == "add"]
s.label("ql", 1010, 132, "customers to load", size=14, style="muted", weight=700)
for i, e in enumerate(adds):
    s.box("q:" + e, 1010, 142 + i * 42, e, w=200, h=34)
s.label("tl", SX + SW / 2, Y0 - 12, "T[j]", size=14, style="muted", weight=700, anchor="middle")
st = Stats()
cur = {"op": None, "n": 0}


def nid(x):
    return "n:" + x.key


def live(id_):
    s.el[id_].pop("_drop", None)
    s.el[id_]["o"] = 1


def sync_chain(j):
    """Lay chain j out left to right and redraw its pointer edges."""
    ch = table.chain(j)
    for p, x in enumerate(ch):
        s.set(nid(x), x=CX + p * (CW + CG), y=ys(j))
        if x.next is not None:
            s.edge("e:" + x.key, nid(x), nid(x.next), directed=True)
            live("e:" + x.key)
        elif "e:" + x.key in s.el:
            s.remove("e:" + x.key)
    if ch:
        s.edge(f"h{j}", f"slot{j}", nid(ch[0]), directed=True)
        live(f"h{j}")
        s.set(f"slot{j}", style="default")
    else:
        if f"h{j}" in s.el:
            s.remove(f"h{j}")
        s.set(f"slot{j}", style="muted")


def counters():
    s.count(customers=table.n, **{"α": f"{table.n / M:.2f}", "comparisons": st.comparisons})


def show_key(email, sub):
    s.box("req", CX, 92, email, sub=sub, w=CW, h=H, style="blue")
    live("req")
    k = string_key(email)
    s.label("hk", CX + CW + 24, 124, f"k = {k:,}   →   h(k) = k mod 7 = {k % M}", size=17, weight=700, style="blue")
    live("hk")


VERB = {"add": "Add", "find": "Find", "delete": "Delete"}


def on_op(op, email, cid):
    cur["op"], cur["email"] = op, email
    cur["n"] += 1
    if op == "add":
        s.remove("q:" + email)
        rest = adds[adds.index(email) + 1:]
        for i, e in enumerate(rest):
            s.set("q:" + e, y=142 + i * 42)
        if email == adds[-1]:
            s.remove("ql")


def hook(event, j, x):
    op, n = cur["op"], cur["n"]
    title = f"{VERB[op]} {cur['email']}"
    phase = "Insert" if op == "add" else ("Search" if op == "find" else "Delete")
    if event == "insert":
        show_key(x.key, x.value)
        s.box(nid(x), CX, 92, x.key, sub=x.value, w=CW, h=H, style="chosen")
        sync_chain(j)
        s.set(f"slot{j}", style="active")
        counters()
        collide = len(table.chain(j)) > 1
        cap = (f"<i>{x.key}</i> hashes to slot <b>{j}</b>, which is already taken: a <b>collision</b>. "
               f"Chaining simply puts the new record at the <b>head</b> of the list, in O(1)." if collide else
               f"<i>{x.key}</i> hashes to slot <b>{j}</b>. CHAINED-HASH-INSERT puts it at the head of list T[{j}].")
        s.step(cap, phase=phase, title=title, dur=(2.6 if n <= 2 or (collide and n == 5) else 1.4), still=(n == 5))
        s.set(nid(x), style="default")
        s.set(f"slot{j}", style="default")
    elif event == "hash":
        show_key(x, "lookup" if op == "find" else "to delete")
        s.set(f"slot{j}", style="active")
        counters()
        s.step(f"Hash the email to slot <b>{j}</b>. Only list T[{j}] can hold it; the other {M - 1} lists are never touched.",
               phase=phase, title=title, dur=2.2)
    elif event == "visit":
        s.set(nid(x), style="active")
        s.pointer("px", nid(x), "x", side="bottom")
        live("px")
        counters()
        hit = x.key == cur["email"]
        s.step(f"Compare with <i>{x.key}</i>: " + ("match." if hit else "not it, follow <i>next</i>."), dur=1.3)
        if not hit:
            s.set(nid(x), style="default")
    elif event == "found":
        s.set(nid(x), style="done")
        counters()
        if op == "find":
            pos = [y.key for y in table.chain(j)].index(x.key) + 1
            s.step(f"Found <b>{x.value}</b> after {pos} "
                   f"comparisons: the cost is the position in one short chain, Θ(1 + α) on average.", dur=2.6)
            s.set(nid(x), style="default")
        s.remove("px")
    elif event == "miss":
        s.set(f"slot{j}", style="red")
        s.remove("px")
        counters()
        if op == "find":
            cap = (f"Reached the end of list T[{j}]: <i>{x}</i> is <b>not a customer</b>. "
                   f"An unsuccessful search walks one whole chain, about α elements.")
        else:
            cap = f"End of list T[{j}]: <i>{x}</i> is not in the directory, so there is <b>nothing to delete</b>."
        s.step(cap, dur=2.8, still=(op == "find"))
        s.set(f"slot{j}", style="default")
    elif event == "delete":
        s.set(nid(x), style="red")
        s.step(f"CHAINED-HASH-DELETE: the list is doubly linked, so unlinking <i>{x.key}</i> just joins its "
               f"<i>prev</i> and <i>next</i> in O(1).", dur=2.4)
    elif event == "deleted":
        s.remove(nid(x), "e:" + x.key)
        sync_chain(j)
        counters()
        s.step(f"Removed. List T[{j}] now holds {len(table.chain(j))} record(s); the other lists are unchanged.",
               dur=2.4, still=True)


table = ChainedHashTable(M, stats=st, on_step=hook)


s.step("A bank keeps customer records keyed by <b>email</b>. A table of only <b>7 slots</b> must hold them, so emails "
       "are turned into integers and hashed with h(k) = k mod 7.", phase="Problem",
       title="Customer lookup by email", dur=3.6, still=True)
summ = run(ops, table, on_op=on_op)
s.remove("req", "hk")
for j in range(M):
    for x in table.chain(j):
        s.set(nid(x), style="done")
counters()
lens = " ".join(str(len(table.chain(j))) for j in range(M))
s.step(f"9 customers in 7 slots: <b>α = 1.29</b>, chain lengths {lens}. 14 requests needed only "
       f"<b>{st.comparisons} key comparisons</b> in total.", phase="Done", title="Directory after all requests",
       dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
