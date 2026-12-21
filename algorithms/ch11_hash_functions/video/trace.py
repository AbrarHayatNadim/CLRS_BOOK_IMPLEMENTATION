"""Animation trace for hash functions: the real functions place each account into a shard."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from hash_functions import UniversalHash, SEED, colliding_pairs, load, methods, shard_loads  # noqa: E402

keys = load(HERE.parent / "data" / "accounts.csv")
n, M = len(keys), 8
KW, KH, KY = 88, 40, 100                 # key cards
BW, BH, BY = 120, 40, 512                # shard base boxes
SW, SH, SG = 110, 24, 3                  # stacked key chips
s = Scene("Hash functions")


def kx(i):
    return row_x(n, i, KW, 8)


def bx(j):
    return row_x(M, j, BW, 18)


for i, k in enumerate(keys):
    s.box(f"k{i}", kx(i), KY, str(k), w=KW, h=KH)
for j in range(M):
    s.box(f"b{j}", bx(j), BY, "0", sub=f"shard {j}", w=BW, h=BH + 8, style="muted")
s.step(f"{n} account numbers from a legacy core-banking system must be spread over <b>8 database shards</b>. "
       f"Every number is a multiple of 16: a hidden pattern a hash function must survive.",
       phase="Problem", title="Spread accounts across 8 shards", dur=3.6, still=True)

u = UniversalHash.from_seed(SEED, M)
FORMULA = ["h(k) = k mod 8", "h(k) = (k · a mod 2³²) >> 29,   a = 2654435769",
           f"h(k) = ((a·k + b) mod p) mod 8,   p = 2³¹−1,  random a, b"]
PLAN = ["Division method: the remainder after dividing by m = 8. With m a power of 2 it keeps only the <b>lowest 3 bits</b> of k.",
        "Multiply-shift: multiply by a fixed odd constant and keep the <b>top 3 bits</b> of the low 32-bit word, so every bit of k matters.",
        f"Universal hashing: pick (a, b) <b>at random</b> when the system starts (here a = {u.a:,}, b = {u.b:,}). "
        f"No fixed key set is bad for most choices."]
PHASE = ["Division", "Multiply-shift", "Universal"]


def explain(meth, k, j):
    if meth == 0:
        return f"{k:,} mod 8 = <b>{j}</b>: its low 3 bits are 000, like every multiple of 16."
    if meth == 1:
        return f"{k:,} × a, low 32 bits, top 3 bits = <b>{j}</b>."
    return f"(({u.a:,} · {k:,} + {u.b:,}) mod p) mod 8 = <b>{j}</b>."


results = []
for meth, (name, h) in enumerate(methods(M)):
    for i in range(n):
        s.set(f"k{i}", x=kx(i), y=KY, w=KW, h=KH, style="default")
    for j in range(M):
        s.set(f"b{j}", text="0", style="muted")
    s.label("f", 640, 176, FORMULA[meth], size=19, weight=800, style="blue", anchor="middle")
    s.el["f"].pop("_drop", None); s.el["f"]["o"] = 1
    s.counters.clear()
    s.count(method=PHASE[meth])
    s.step(PLAN[meth], phase=PHASE[meth], title=f"{PHASE[meth]} hashing", dur=3.2)
    stack = [0] * M

    def hook(i, k, j, meth=meth, stack=stack):
        stack[j] += 1
        y = BY - 6 - stack[j] * (SH + SG)
        s.set(f"k{i}", x=bx(j) + (BW - SW) / 2, y=y, w=SW, h=SH, style="active" if i < 3 else "default")
        s.set(f"b{j}", text=str(stack[j]), style="default")
        if i < 3:
            s.step(f"Account {i + 1}: " + explain(meth, k, j), dur=1.8)
            s.set(f"k{i}", style="default")

    loads = shard_loads(keys, h, M, on_step=hook)
    pairs = colliding_pairs(loads)
    results.append((loads, pairs))
    s.step(f"The other {n - 3} accounts follow the same rule.", dur=2.0)
    for j in range(M):
        s.set(f"b{j}", style="red" if loads[j] >= 4 else ("muted" if loads[j] == 0 else "done"))
    s.count(method=PHASE[meth], **{"max load": max(loads), "colliding pairs": pairs})
    verdict = ["<b>All 12 accounts land on shard 0</b>: 66 colliding pairs, one overloaded server and 7 idle ones.",
               f"Loads {' '.join(map(str, loads))}: max <b>{max(loads)}</b>, only <b>{pairs} colliding pairs</b>, "
               f"close to the 8.25 of a perfectly random function.",
               f"Loads {' '.join(map(str, loads))}: max <b>{max(loads)}</b>, <b>{pairs} colliding pairs</b>. On average over "
               f"the random choice of (a, b), any 12 distinct keys give at most 66/8 = 8.25."]
    s.step(verdict[meth], dur=3.4, still=True)
    s.remove("f")

for i in range(n):
    s.set(f"k{i}", style="muted")
cards = [("k mod 8", "red"), ("multiply-shift", "blue"), ("universal", "done")]
for meth, (lab, sty) in enumerate(cards):
    loads, pairs = results[meth]
    s.box(f"sum{meth}", row_x(3, meth, 330, 40), KY, f"{lab}: {pairs} pairs", sub=f"loads {' '.join(map(str, loads))}",
          w=330, h=60, style=sty)
for j in range(M):
    s.set(f"b{j}", style="default")
s.label("shown", 640, 250, "shards below: the universal hash", size=15, style="muted", weight=700, anchor="middle")
s.counters.clear()
s.count(**{"k mod 8": results[0][1], "multiply-shift": results[1][1], "universal": results[2][1]})
s.step("Patterned keys broke the division method (66 colliding pairs). Multiply-shift (7) and a universal function (12) "
       "spread the same accounts; universal hashing also gives a <b>guarantee against adversarial keys</b>.",
       phase="Done", title="Which hash function to use?", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
