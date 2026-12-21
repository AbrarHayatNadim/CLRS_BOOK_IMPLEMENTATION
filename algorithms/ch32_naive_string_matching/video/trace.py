"""Animation trace for naive string matching, driven by the real implementation's hook.
Row 1: the transaction description (text T). Row 2: the keyword (pattern P), which slides one
place right per shift. Row 3: how many character comparisons each shift cost."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from naive_string_matching import Stats, load, naive_string_matcher  # noqa: E402

keyword, rows = load(HERE.parent / "data")
TXN, T = rows[1]                     # "GOOGLE GIFT CARD": the transaction we animate
P = keyword
n, m = len(T), len(P)
BW, GAP, TY, PY, CY = 64, 6, 150, 262, 430


def x(i):
    return row_x(n, i, BW, GAP)


def show(ch):
    return "·" if ch == " " else ch


s = Scene("Naive string matching")
for i, ch in enumerate(T):
    s.box(f"t{i}", x(i), TY, show(ch), w=BW, h=60, tag=str(i))
s.label("tl", x(0), TY - 16, f"{TXN} description (text T, n = {n}; · = space)", size=15, weight=700)
s.step(f"Before releasing payment <i>{TXN}</i>, the bank screens its description for the scam keyword "
       f"<b>{P}</b> (gift-card scams are a classic fraud pattern).", phase="Problem",
       title="Screen a transaction for a scam keyword", dur=3.8, still=True)

for k, ch in enumerate(P):
    s.box(f"p{k}", x(k), PY, ch, w=BW, h=60, style="blue")
s.label("pl", x(0), PY + 84, f"keyword (pattern P, m = {m})", size=15, weight=700, style="blue")
s.pointer("sp", "p0", "s = 0", side="bottom", style="blue")
s.label("cl", x(0), CY - 14, "character comparisons made at each shift s", size=15, weight=700)
for sh in range(n - m + 1):
    s.box(f"c{sh}", x(sh), CY, "", w=BW, h=46, style="muted", tag=f"s={sh}")
s.step(f"NAIVE-STRING-MATCHER tries every shift s = 0 … {n - m}: line the keyword up under the text "
       f"and compare left to right until a character differs.", phase="Plan",
       title="Slide the keyword along the text", dur=3.6)

st = Stats()
DETAIL = {0, 3, 7}


def hook(event, sh, k, ok):
    for i in range(n):
        s.set(f"t{i}", style="default")
    s.hide("pl")
    for j in range(m):
        s.set(f"p{j}", x=x(sh + j))
        if j < k:
            st_ = "done"
        elif j == k and not ok:
            st_ = "red"
        else:
            st_ = "muted"
        s.set(f"p{j}", style=st_ if st_ != "muted" else "blue")
        if st_ != "muted":
            s.set(f"t{sh + j}", style=st_)
    s.set("sp", text=f"s = {sh}")
    used = k if ok else k + 1
    s.set(f"c{sh}", text=str(used), style="done" if ok else ("active" if used > 1 else "default"))
    s.count(shift=sh, comparisons=st.comparisons, matches=len(found) + ok)
    if ok:
        found.append(sh)
        cap = (f"Shift {sh}: all {m} characters agree, <b>{T[sh:sh + m]}</b> = {P}. "
               f"Keyword found at shift <b>{sh}</b>: this payment is flagged for review.")
        s.step(cap, phase=f"Shift {sh}", title=f"Shift {sh}: match!", dur=3.5, still=True)
    elif sh in DETAIL:
        if k == 0:
            cap = (f"Shift {sh}: T[{sh}] = '{show(T[sh])}' ≠ '{P[0]}'. The first comparison fails, "
                   f"so this shift costs just <b>1</b> comparison.")
        else:
            cap = (f"Shift {sh}: {k} character{'s agree' if k > 1 else ' agrees'} ('{T[sh:sh + k]}'), then "
                   f"'{show(T[sh + k])}' ≠ '{P[k]}'. A near miss costs <b>{k + 1}</b> comparisons.")
        s.step(cap, phase=f"Shift {sh}", title=f"Shift {sh}: compare {P} with T[{sh}..{sh + m - 1}]",
               dur=2.8, still=(sh == 3))
    else:
        cap = (f"Shift {sh}: '{show(T[sh + k])}' ≠ '{P[k]}' after {k} matching character{'s' if k != 1 else ''}. "
               f"Slide one place right.")
        s.step(cap, phase=f"Shift {sh}", title=f"Shift {sh}: compare {P} with T[{sh}..{sh + m - 1}]", dur=2.0)


found = []
naive_string_matcher(T, P, st, on_step=hook)

# ------------------------------------------------------------- all transactions
for i in range(n):
    s.set(f"t{i}", style="done" if found and found[0] <= i < found[0] + m else "muted")
for j in range(m):
    s.set(f"p{j}", style="done", x=x(found[0] + j))
s.remove("sp")
total = Stats()
lines = []
for t, d in rows:
    sh = naive_string_matcher(d, P, total)
    lines.append((t, d, sh))
for sh in range(n - m + 1):
    s.remove(f"c{sh}")
s.remove("cl")
for r, (t, d, sh) in enumerate(lines):
    s.label(f"r{r}", x(0), CY - 30 + r * 26, f"{t}  {d}", size=16, weight=600,
            style="active" if sh else "muted")
    s.label(f"q{r}", x(0) + 420, CY - 30 + r * 26, f"FLAG, shift {', '.join(map(str, sh))}" if sh else "clear",
            size=16, weight=800 if sh else 500, style="active" if sh else "muted")
flagged = sum(1 for *_, sh in lines if sh)
s.count(shift="-", comparisons=total.comparisons, matches=sum(len(sh) for *_, sh in lines))
s.step(f"The same scan over all {len(rows)} descriptions: <b>{flagged} flagged</b>, "
       f"{sum(len(sh) for *_, sh in lines)} keyword hits, {total.comparisons} comparisons. Note <i>AEON GIFTSHOP</i>: "
       f"substring search also catches harmless words, so hits go to a human reviewer.",
       phase="Done", title="Scan result for the whole batch", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
