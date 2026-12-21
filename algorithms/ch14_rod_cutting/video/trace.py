"""Animation trace for rod cutting, driven by the real implementation's hook.
Rows: price p (per piece length), revenue table r[0..n], first-cut table s[0..n], and the bar being cut."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from rod_cutting import Counter, cut_rod, cut_rod_solution, extended_bottom_up_cut_rod, load  # noqa: E402

p = load(HERE.parent / "data" / "steel_bar_prices.csv")
n = len(p)
CW, GAP = 110, 12
PY, RY, SY, BY = 112, 232, 342, 470


def cx(j):
    return row_x(n + 1, j, CW, GAP)


def span(a, length):
    """x and width of a bar segment covering lengths a+1 .. a+length (columns a+1 .. a+length)."""
    return cx(a + 1), length * CW + (length - 1) * GAP


s = Scene("Rod cutting")
for t, y, txt in (("lp", PY, "p"), ("lr", RY, "r"), ("ls", SY, "s"), ("lb", BY, "bar")):
    s.label(t, 28, y + 38, txt, size=20, weight=800)
for i in range(1, n + 1):
    s.box(f"p{i}", cx(i), PY, f"RM {p[i - 1]}", sub=f"{i} m piece", w=CW)
x, w = span(0, n)
s.box("bar", x, BY, f"RM {p[n - 1]} uncut", sub=f"one {n} m steel bar", w=w, h=70, style="blue")
s.hide("lr", "ls")
s.step(f"A steel service centre stocks <b>{n} m bars</b>. Pieces of 1 to {n} m sell at the prices in row p. "
       f"Sold whole, a bar earns RM {p[n - 1]}. Which cuts earn the most?",
       phase="Problem", title="Cut a steel bar for the most revenue", dur=3.4, still=True)

s.remove("bar")
for j in range(n + 1):
    s.box(f"r{j}", cx(j), RY, "0" if j == 0 else "", sub=f"r[{j}]", w=CW, style="done" if j == 0 else "muted")
    s.box(f"s{j}", cx(j), SY, "–" if j == 0 else "", sub=f"s[{j}]", w=CW, style="muted")
s.show("lr", "ls")
s.step("BOTTOM-UP-CUT-ROD solves lengths 0, 1, 2, … in order. r[j] = best revenue for j m, s[j] = size of its "
       "first piece. An empty bar earns <b>r[0] = 0</b>.",
       phase="Plan", title="EXTENDED-BOTTOM-UP-CUT-ROD: small lengths first", dur=3.0)

cnt = Counter()
DETAIL = 3              # lengths shown candidate by candidate
seg = []                # bar segment ids currently on screen


def clear_highlights():
    for i in range(1, n + 1):
        s.set(f"p{i}", style="default")
    for j in range(n + 1):
        if s.el[f"r{j}"]["text"] != "":
            s.set(f"r{j}", style="default")


def draw_bar(j, i, rest_val):
    """The bar of length j split into a first piece of i m and a remainder of j - i m."""
    s.remove(*seg)
    seg.clear()
    x, w = span(0, i)
    s.box(f"pc{j}_{i}", x, BY, f"RM {p[i - 1]}", sub=f"first piece {i} m", w=w, h=70, style="chosen")
    seg.append(f"pc{j}_{i}")
    if j > i:
        x, w = span(i, j - i)
        s.box(f"rest{j}_{i}", x, BY, f"RM {rest_val}", sub=(f"r[{j - i}]" if j - i == 1 else f"best for {j - i} m = r[{j - i}]"), w=w, h=70, style="blue")
        seg.append(f"rest{j}_{i}")


best = {}


def hook(event, j, i, v, r, sarr):
    s.count(length=j, checks=cnt.checks)
    if event == "try":
        improved = v > best.get(j, -1)
        best[j] = max(best.get(j, -1), v)
        if j > DETAIL:
            return
        clear_highlights()
        s.set(f"p{i}", style="active")
        s.set(f"r{j - i}", style="blue")
        s.set(f"r{j}", style="active", text=str(best[j]))
        draw_bar(j, i, r[j - i])
        cap = (f"Length {j}, first piece <b>{i} m</b>: RM {p[i - 1]} + r[{j - i}] = RM {r[j - i]} gives "
               f"<b>RM {v}</b>." + (" Best so far." if improved else
                (f" A tie with RM {best[j]}: the first plan found is kept." if v == best[j] else
                 f" Worse than RM {best[j]}.")))
        s.step(cap, phase=f"Length {j}", title=f"r[{j}]: try every first piece i = 1..{j}", dur=1.8,
               still=(j == 3 and i == 2))
    elif event == "set":
        clear_highlights()
        s.set(f"r{j}", text=str(v), style="done")
        s.set(f"s{j}", text=f"{i} m", style="done")
        if j <= DETAIL:
            s.set(f"p{i}", style="active")
            s.set(f"r{j - i}", style="blue")
            draw_bar(j, i, r[j - i])
            s.step(f"Best for {j} m: <b>r[{j}] = RM {v}</b>, first piece <b>s[{j}] = {i} m</b>. "
                   f"Every longer length can now reuse this answer.", dur=1.8)
        else:
            s.set(f"p{i}", style="active")
            s.set(f"r{j - i}", style="blue")
            draw_bar(j, i, r[j - i])
            s.step(f"Length {j}: of the {j} candidates p[i] + r[{j} − i], the best is a {i} m first piece: "
                   f"RM {p[i - 1]} + RM {r[j - i]} = <b>RM {v}</b>.",
                   phase=f"Length {j}", title=f"Fill r[{j}] from the shorter answers", dur=2.2,
                   still=(j == n))
        s.set(f"s{j}", style="default")
        s.set(f"r{j}", style="default")


r, sarr = extended_bottom_up_cut_rod(p, n, cnt, on_step=hook)
pieces = cut_rod_solution(sarr, n)
naive = Counter()
cut_rod(p, n, naive)

# ------------------------------------------------------------------ trace back the cuts
clear_highlights()
s.remove(*seg)
seg.clear()
left, used = n, 0
for k, piece in enumerate(pieces):
    s.set(f"s{left}", style="active")
    s.pointer("pn", f"s{left}", f"n = {left}", side="top")
    x, w = span(used, piece)
    s.box(f"cut{k}", x, BY, f"RM {p[piece - 1]}", sub=f"{piece} m piece", w=w, h=70, style="done")
    rest = left - piece
    cap = (f"PRINT-CUT-ROD-SOLUTION: s[{left}] = {piece}, so cut a <b>{piece} m</b> piece (RM {p[piece - 1]})"
           + (f" and look up s[{rest}] for the remaining {rest} m." if rest else ". Nothing is left: the plan is complete."))
    s.step(cap, phase="Trace back", title="Read the cuts back from s[ ]", dur=2.2)
    s.set(f"s{left}", style="blue")
    used += piece
    left = rest

s.remove("pn")
s.set(f"r{n}", style="done")
s.count(length=n, checks=cnt.checks)
s.step(f"Cut the bar into <b>{' + '.join(f'{x} m' for x in pieces)}</b> for <b>RM {r[n]}</b>, RM {r[n] - p[n - 1]} more "
       f"than selling it whole. {cnt.checks} table checks instead of {naive.calls} calls of plain recursion.",
       phase="Done", title="Best cutting plan", dur=4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
