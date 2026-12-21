"""Animation trace for the suffix array and LCP array, driven by the real implementation's hooks.
Top: the DNA read. Below: one row per suffix (rank, start i, rank pair, the suffix itself, lcp);
rows glide into their sorted order after each prefix-doubling round."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from suffix_array import Stats, compute_lcp, compute_suffix_array, load, longest_repeat  # noqa: E402

cfg = load(HERE.parent / "data" / "dna_read.txt")
T = cfg["read"]
n = len(T)
TY, HY, RY0, RH, RG = 96, 180, 188, 29, 3
X0, RW = 120, 760
CX = {"rank": X0 + 34, "i": X0 + 96, "pair": X0 + 190, "suf": X0 + 290, "lcp": X0 + 712}
CW = 21                                         # spacing of suffix characters


def ry(pos):
    return RY0 + pos * (RH + RG)


s = Scene("Suffix array and LCP array")
for i, ch in enumerate(T):
    s.box(f"t{i}", row_x(n, i, 60, 4), TY, ch, w=60, h=46, tag=str(i))
s.label("tl", row_x(n, 0, 60, 4), TY - 12, "DNA read fragment (text T)", size=15, weight=700)
s.step(f"A lab has a short DNA read <b>{T}</b>. Repeated motifs matter for primer design and assembly. "
       f"Which motif repeats longest, and where? Sorting all suffixes answers it.", phase="Problem",
       title="Find the longest repeated motif in a DNA read", dur=3.6, still=True)

heads = [("rank", "rank"), ("i", "i"), ("pair", "pair (L, R)"), ("suf", "suffix T[i..]"), ("lcp", "lcp")]
for key, text in heads:
    s.label(f"H{key}", CX[key], HY, text, size=14, weight=700, style="muted",
            anchor="start" if key == "suf" else "middle")
s.hide("Hlcp")
for i in range(n):
    y = ry(i)
    s.box(f"row{i}", X0, y, "", w=RW, h=RH, style="default")
    s.label(f"rk{i}", CX["rank"], y + 20, "", size=16, weight=700, anchor="middle", style="muted")
    s.label(f"ix{i}", CX["i"], y + 20, str(i), size=16, weight=800, anchor="middle")
    s.label(f"pr{i}", CX["pair"], y + 20, "", size=16, weight=600, anchor="middle", style="blue")
    for c in range(n - i):
        s.label(f"c{i}_{c}", CX["suf"] + c * CW, y + 21, T[i + c], size=18, weight=700)
    s.label(f"lc{i}", CX["lcp"], y + 20, "", size=17, weight=800, anchor="middle", style="active")
st = Stats()
pos_of = list(range(n))                          # current row position of each suffix
state = {"l": 2}


def place(order):
    for p, i in enumerate(order):
        pos_of[i] = p
        y = ry(p)
        s.set(f"row{i}", y=y)
        for key in ("rk", "ix", "pr", "lc"):
            s.set(f"{key}{i}", y=y + 20)
        for c in range(n - i):
            s.set(f"c{i}_{c}", y=y + 21)


def shade(l):
    """First l characters of every suffix in orange: the part the current order is based on."""
    for i in range(n):
        for c in range(n - i):
            s.set(f"c{i}_{c}", style="active" if c < l else "default")


def ch(v):
    return chr(v) if v else "–"


def note(lines):
    for k in range(4):
        if f"nl{k}" not in s.el:
            s.label(f"nl{k}", 905, 230 + k * 24, "", size=15, weight=600)
        s.set(f"nl{k}", text=lines[k] if k < len(lines) else "")


def hook(event, l, data):
    if state.get("final"):                          # order already final: summarise CLRS's remaining rounds
        if event == "ranks":
            for i in range(n):
                s.set(f"rk{i}", text=str(data[i]), style="default")
        elif event == "pairs":
            for e in data:
                s.set(f"pr{e[2]}", text=f"({e[0]}, {e[1]})")
        else:
            place([e[2] for e in data])
            s.step(f"The loop runs while l < n, so CLRS performs one more re-rank and sort (pairs for the first "
                   f"{min(l, n)} letters). All ranks are already distinct, so nothing moves.",
                   phase=f"Round {l.bit_length() - 1}", title="Last round: nothing changes", dur=2.6)
        return
    if event == "pairs":
        order = [e[2] for e in data]
        place(order)
        for e in data:
            i = e[2]
            s.set(f"pr{i}", text=f"({ch(e[0])}, {ch(e[1])})" if l == 2 else f"({e[0]}, {e[1]})")
        shade(l)
        if l == 2:
            s.step(f"Write down all {n} suffixes. Round 1 describes each suffix by a pair: its first and second "
                   f"letter (– past the end). Sorting the pairs orders the suffixes by their first 2 letters.",
                   phase="Pairs", title="COMPUTE-SUFFIX-ARRAY: one row per suffix", dur=3.4)
        else:
            h = l // 2
            note([f"pair for suffix i:", f"L = rank of its first {h} letters", f"R = rank of the {h} letters",
                  f"    starting at i + {h} (0 = none)"])
            s.step(f"Doubling: the first {l} letters of suffix i are its first {h} plus the first {h} of suffix i + {h}. "
                   f"Both already have ranks, so pair (rank[i], rank[i+{h}]) orders {l} letters in one sort.",
                   phase=f"Round {l.bit_length() - 1}", title=f"Pairs describe the first {l} letters", dur=3.6,
                   still=(l == 4))
    elif event == "sorted":
        place([e[2] for e in data])
        ties = sum(1 for a, b in zip(data, data[1:]) if a[:2] == b[:2])
        state["final"] = ties == 0
        s.step(f"Sort the rows by pair. The suffixes are now ordered by their first <b>{l}</b> letters"
               + (f"; {ties} pair{'s' if ties > 1 else ''} of neighbouring rows still tie{'' if ties > 1 else 's'}." if ties else
                  ": no ties are left, so the order is final."),
               phase=f"Round {l.bit_length() - 1}", title=f"Sorted by the first {min(l, n)} letters", dur=3.0)
    elif event == "ranks":
        for i in range(n):
            s.set(f"rk{i}", text=str(data[i]), style="default")
        s.step(f"MAKE-RANKS: walk down the sorted rows; equal pairs share a rank, a new pair gets the next rank. "
               f"Ranks now encode the order of the first {l} letters as small numbers.",
               phase=f"Round {l.bit_length() - 1}", title=f"MAKE-RANKS for prefixes of length {l}", dur=3.0)


SA = compute_suffix_array(T, st, on_step=hook)
for p, i in enumerate(SA):
    s.set(f"rk{i}", text=str(p + 1), style="done")
for i in range(n):
    for c in range(n - i):
        s.set(f"c{i}_{c}", style="default")
s.count(rounds=st.rounds)
note(["suffix array SA =", "[" + ", ".join(map(str, SA[:6])) + ",", " " + ", ".join(map(str, SA[6:])) + "]"])
s.step(f"After {st.rounds} sorts every suffix has its own rank: the <b>suffix array</b> SA lists the starts in "
       f"alphabetical order. Any motif's occurrences now sit in adjacent rows.", phase="Suffix array",
       title="The suffix array of the read", dur=3.6, still=True)

# ------------------------------------------------------------------ COMPUTE-LCP
s.show("Hlcp")
note(["lcp = letters shared with", "the row above.", "Visit suffixes in text order:", "lcp drops by at most 1."])
s.step("COMPUTE-LCP: for each row, count the letters it shares with the row above. Visiting suffixes in "
       "<b>text order</b> lets each answer start from the previous one minus 1, so the total work is O(n).",
       phase="LCP", title="COMPUTE-LCP in linear time", dur=3.4)
prev = {"l": 0}
DETAIL = {0, 1, 7}


def lcp_hook(event, i, j, k, l):
    for a in range(n):
        s.set(f"row{a}", style="default")
        for c in range(n - a):
            s.set(f"c{a}_{c}", style="default")
    s.set(f"row{i}", style="active")
    s.set(f"row{j}", style="blue")
    for c in range(l):
        s.set(f"c{i}_{c}", style="done")
        s.set(f"c{j}_{c}", style="done")
    s.set(f"lc{i}", text=str(l))
    s.count(rounds=st.rounds, **{"lcp comparisons": st.lcp_comparisons})
    start = max(prev["l"] - 1, 0) if i > 0 else 0
    if i in DETAIL:
        cap = (f"Suffix {i} ({T[i:i + 6]}{'…' if n - i > 6 else ''}) vs the row above, suffix {j}: they share "
               f"<b>{l}</b> letter{'s' if l != 1 else ''}" +
               (f". The previous answer guaranteed {start} already, so those were not re-compared." if start else ".")
               )
        s.step(cap, phase="LCP", title=f"lcp of suffix {i} and suffix {j} = {l}", dur=3.2, still=False)
    else:
        s.step(f"Suffix {i} vs suffix {j}: lcp = <b>{l}</b>" + (f" (started from {start})." if start else "."),
               phase="LCP", title=f"lcp of suffix {i} and suffix {j} = {l}", dur=1.7)
    prev["l"] = l


lcp = compute_lcp(T, SA, st, on_step=lcp_hook)
s.set(f"lc{SA[0]}", text="0", style="muted")
rep, where = longest_repeat(T, SA, lcp)
best = max(range(n), key=lambda r: (lcp[r], -r))
a, b = SA[best - 1], SA[best]
for r in range(n):
    s.set(f"row{r}", style="default")
    for c in range(n - r):
        s.set(f"c{r}_{c}", style="default")
for r in (a, b):
    s.set(f"row{r}", style="done")
    for c in range(len(rep)):
        s.set(f"c{r}_{c}", style="active")
for p in where:
    for c in range(p, p + len(rep)):
        s.set(f"t{c}", style="done")
note([f"max lcp = {lcp[best]}", f"motif {rep}", f"at positions {', '.join(map(str, where))}"])
s.step(f"The largest lcp is <b>{lcp[best]}</b>, between suffixes {a} and {b}: the longest repeated motif is "
       f"<b>{rep}</b>, at positions {' and '.join(map(str, where))}. Every repeat shows up as a pair of adjacent rows.",
       phase="Done", title=f"Longest repeated motif: {rep}", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
