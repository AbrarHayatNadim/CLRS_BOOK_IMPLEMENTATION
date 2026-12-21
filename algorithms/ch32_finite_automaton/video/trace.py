"""Animation trace for finite-automaton matching, driven by the real implementation's hooks.
Top: the login event stream (text T) with times. Left: the automaton, one node per state
q = 0..m. Right: the transition table delta(q, a)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from finite_automaton import Stats, compute_transition_function, finite_automaton_matcher, load  # noqa: E402

sigma, P, events = load(HERE.parent / "data")
T = "".join(e for _, e in events)
n, m = len(T), len(P)
BW, GAP, TY = 60, 4, 112
NY, NX0, NDX = 360, 110, 160             # automaton nodes
TX0, TCW, TCH, TY0 = 900, 70, 40, 246     # transition table
NAMES = {"F": "failed", "S": "success", "L": "logout"}


def x(i):
    return row_x(n, i, BW, GAP)


def nx(q):
    return NX0 + q * NDX


s = Scene("Finite-automaton matching")
for i, (tm, ev) in enumerate(events):
    s.box(f"t{i}", x(i), TY, ev, w=BW, h=56, tag=tm)
s.label("tl", x(0), TY - 14, "one account's login events (F = failed, S = success, L = logout)", size=15, weight=700)
s.step(f"A login monitor watches each account for the brute-force signature <b>{P}</b>: three failed logins "
       f"in a row, then a success, so a guessed password may have worked.", phase="Problem",
       title="Detect a brute-force login signature", dur=3.4, still=True)

for q in range(m + 1):
    s.node(f"q{q}", nx(q), NY, str(q), sub=(P[:q] if q else "ε"), r=28, style="muted")
s.label("al", NX0 - 28, NY - 150, "automaton: state q = signature characters seen so far", size=15, weight=700)
s.label("zl", NX0 - 28, NY + 110, "edges into state 0 are not drawn (see the table)", size=14, style="muted")
s.label("dl", TX0, TY0 - 18, "transition table δ(q, a)", size=15, weight=700)
s.box("hq", TX0, TY0, "q", w=TCW, h=TCH, style="muted")
for c, a in enumerate(sigma):
    s.box(f"h{a}", TX0 + (c + 1) * (TCW + 4), TY0, a, w=TCW, h=TCH, style="blue")
for q in range(m + 1):
    s.box(f"r{q}", TX0, TY0 + (q + 1) * (TCH + 6), str(q), w=TCW, h=TCH, style="muted")
    for c, a in enumerate(sigma):
        s.box(f"d{q}{a}", TX0 + (c + 1) * (TCW + 4), TY0 + (q + 1) * (TCH + 6), "", w=TCW, h=TCH, style="muted")
s.step(f"Plan: build an automaton with {m + 1} states. State q means \"the last q events are the first q "
       f"characters of {P}\"; state {m} means the signature just completed.", phase="Plan",
       title="One state per signature prefix", dur=3.4)

st = Stats()
rows = {}
loop_text = {}


def draw_row(q):
    """Edges for row q of delta: forward edge, back edges, self-loops as labels."""
    by_target = {}
    for a in sigma:
        by_target.setdefault(rows[q][a], []).append(a)
    for tgt, chars in by_target.items():
        lab = ",".join(chars)
        if tgt == q:
            loop_text[q] = lab
            s.label(f"loop{q}", nx(q), NY - 44, f"{lab} ↺", size=15, weight=800, anchor="middle", style="active")
        elif tgt == q + 1:
            s.edge(f"e{q}_{tgt}", f"q{q}", f"q{tgt}", label=lab, directed=True, style="active")
        elif tgt == 0:
            pass                                     # edges to state 0 are omitted, as in CLRS Figure 32.7
        else:
            s.edge(f"e{q}_{tgt}", f"q{q}", f"q{tgt}", label=lab, directed=True, style="active", bend=-110)


def delta_hook(event, q, a, k):
    rows.setdefault(q, {})[a] = k
    s.set(f"d{q}{a}", text=str(k), style="active")
    if a != sigma[-1]:
        return
    s.set(f"r{q}", style="active")
    s.set(f"q{q}", style="active")
    draw_row(q)
    s.count(**{"suffix checks": st.suffix_checks})
    w = P[:q]
    if q < 3:
        cap = (f"Row {q}: after \"{w or 'ε'}\", an F extends the signature to state <b>{q + 1}</b>; "
               f"S or L breaks it. No prefix of {P} ends in S or L there, so back to <b>0</b>.")
        if q == 0:
            cap = (f"Row 0: δ(q, a) = length of the longest prefix of {P} that is a suffix of P_q·a. "
                   f"From 0, F starts the signature (state <b>1</b>); S or L leave nothing (state 0).")
        still = False
    elif q == 3:
        cap = (f"Row 3 (\"FFF\"): S completes the signature, state <b>4</b>. A 4th F gives \"FFFF\", whose "
               f"longest suffix that starts {P} is \"FFF\": stay in <b>3</b>. L resets to 0.")
        still = True
    else:
        cap = (f"Row 4 (\"FFFS\" just seen): a new F gives \"FFFSF\", whose suffix \"F\" may begin the next "
               f"attack: go to <b>1</b>, not 0. That reuse makes overlapping matches free.")
        still = False
    s.step(cap, phase="Build δ", title=f"COMPUTE-TRANSITION-FUNCTION: row q = {q}", dur=3.4 if q >= 3 else 2.6,
           still=still)
    for a2 in sigma:
        s.set(f"d{q}{a2}", style="default")
    s.set(f"r{q}", style="muted")
    s.set(f"q{q}", style="default")
    for e in list(s.el):
        if e.startswith("e") and s.el[e]["kind"] == "edge":
            s.set(e, style="muted")
        if e.startswith("loop"):
            s.set(e, style="muted")


delta = compute_transition_function(P, sigma, st, on_step=delta_hook)
s.set("q0", style="active")
s.count(**{"suffix checks": st.suffix_checks}, transitions=0, alerts=0)
s.step(f"δ is built ({st.suffix_checks} suffix checks, done once). Now FINITE-AUTOMATON-MATCHER reads the events: "
       f"one table lookup per event, never looking back.", phase="Scan", title="FINITE-AUTOMATON-MATCHER", dur=3.0)

alerts = []
DETAIL = {0, 4, 7, 8, 13}


def read_hook(event, i, before, after, hit):
    a = T[i]
    for j in range(n):
        if s.el[f"t{j}"].get("style") == "active":
            s.set(f"t{j}", style="default")
    s.set(f"t{i}", style="active")
    for q in range(m + 1):
        s.set(f"q{q}", style="default")
    for e in list(s.el):
        if (e.startswith("e") and s.el[e]["kind"] == "edge") or e.startswith("loop"):
            s.set(e, style="muted")
    for q in range(m + 1):
        for a2 in sigma:
            s.set(f"d{q}{a2}", style="default")
    s.set(f"d{before}{a}", style="active")
    if after == before:
        s.set(f"loop{before}", style="active")
    elif f"e{before}_{after}" in s.el:
        s.set(f"e{before}_{after}", style="active")
    s.set(f"q{after}", style="done" if hit else "active")
    if hit:
        alerts.append(i)
        for j in range(i - m + 1, i + 1):
            s.set(f"t{j}", style="done")
    for j in alerts:
        for jj in range(j - m + 1, j + 1):
            if jj != i:
                s.set(f"t{jj}", style="done")
    s.count(**{"suffix checks": st.suffix_checks}, transitions=st.transitions, alerts=len(alerts))
    tm = events[i][0]
    if hit:
        cap = (f"{tm}: success after three failures. δ({before}, {a}) = <b>{m}</b>, the accepting state: "
               f"signature at shift <b>{i - m + 1}</b>. Alert: lock the account and ask for 2FA.")
        s.step(cap, phase=f"Event {i}", title=f"Alert at {tm}", dur=3.6, still=len(alerts) == 1)
    elif i in DETAIL:
        if after == before:
            cap = (f"{tm}: a 4th failure. δ({before}, F) = {after}: the last three events are still FFF, "
                   f"so the attack is still one success away.")
        elif after == 0:
            cap = f"{tm}: {NAMES[a]} after \"{P[:before]}\". δ({before}, {a}) = <b>0</b>: the signature is broken."
        else:
            cap = f"{tm}: {NAMES[a]} login. δ({before}, {a}) = <b>{after}</b>: \"{P[:after]}\" is in progress."
        s.step(cap, phase=f"Event {i}", title=f"Read {a} at {tm}: state {before} → {after}", dur=2.8)
    else:
        s.step(f"{tm}: {NAMES[a]}. δ({before}, {a}) = {after}.", phase=f"Event {i}",
               title=f"Read {a} at {tm}: state {before} → {after}", dur=1.7)


shifts = finite_automaton_matcher(T, delta, m, st, on_step=read_hook)
for j in range(n):
    s.set(f"t{j}", style="done" if any(sh <= j < sh + m for sh in shifts) else "muted")
for q in range(m + 1):
    s.set(f"q{q}", style="done" if q == m else "default")
    for a2 in sigma:
        s.set(f"d{q}{a2}", style="default")
s.set(f"d{m - 1}{P[-1]}", style="done")
times = [events[sh + m - 1][0] for sh in shifts]
s.step(f"{n} events, {st.transitions} table lookups, no event read twice: <b>{len(shifts)} alerts</b> at "
       f"<b>{' and '.join(times)}</b> (shifts {', '.join(map(str, shifts))}). The 08:16 success after only two "
       f"failures is correctly ignored.", phase="Done", title="Two brute-force alerts", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
