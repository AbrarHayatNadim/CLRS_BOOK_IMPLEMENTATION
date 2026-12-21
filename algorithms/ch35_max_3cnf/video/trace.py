"""Animation trace for randomized MAX-3-CNF, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from max_3cnf import SEED, TRIALS, Lcg, expected_satisfied, load, max_3cnf_random, optimum, repeated_runs, satisfied  # noqa: E402

inst = load(HERE.parent / "data" / "roster_clauses.csv")
V, CL = inst.variables, inst.clauses
n, m = len(V), len(CL)
VW, CWID, CH = 130, 216, 70
VY, CY = 100, (222, 318)


def lit_txt(lit):
    v, neg = lit
    return ("¬" if neg else "") + V[v]


def clause_txt(c):
    return " ∨ ".join(lit_txt(l) for l in c)


def cpos(i):
    return row_x(5, i % 5, CWID, 14), CY[i // 5]


s = Scene("Randomized MAX-3-CNF")
for v in range(n):
    s.box(V[v], row_x(n, v, VW, 16), VY, f"{V[v]} = ?", sub=f"nurse {v + 1}", w=VW, h=68)
for i, c in enumerate(CL):
    s.box(f"c{i}", *cpos(i), clause_txt(c), sub=inst.ids[i], w=CWID, h=CH)
s.step(f"A clinic drafts a Saturday roster: <b>N1…N{n}</b> say whether each nurse works. {m} rules each link three "
       f"nurses, e.g. C1 = <i>Ward A needs N1 or N2 or N3</i>. Satisfy <b>as many rules as possible</b>.",
       phase="Problem", title="Roster 6 nurses under 10 three-way rules", dur=4.6, still=True)
s.step("MAX-3-CNF is NP-hard. The randomized algorithm just flips a fair coin for every nurse. A rule fails only if "
       "<b>all three</b> of its literals come out false: probability (1/2)³ = <b>1/8</b>.",
       phase="Plan", title="Flip a fair coin for every variable", dur=4.2)


def hook(event, a, b):
    if event == "flip":
        v, val = a, b
        s.set(V[v], text=f"{V[v]} = {'T' if val else 'F'}", sub="works" if val else "off", style="active")
        s.step(f"Coin for <b>{V[v]}</b>: {'heads, nurse ' + str(v + 1) + ' works' if val else 'tails, nurse ' + str(v + 1) + ' is off'}"
               f" (LCG seed {SEED}).", phase="Flip coins", title="Random roster, one coin per nurse",
               dur=1.6 if v < 2 else 1.2)
        s.set(V[v], style="blue" if val else "default")
    else:
        sat, x = a, b
        for i, ok in enumerate(sat):
            s.set(f"c{i}", style="done" if ok else "red")
        s.count(satisfied=f"{sum(sat)}/{m}")
        bad = [i for i, ok in enumerate(sat) if not ok]
        s.step(f"Check every rule: <b>{sum(sat)} of {m}</b> hold (green). "
               + (f"{', '.join(inst.ids[i] for i in bad)} fails (red)." if bad else "None fails."),
               phase="Evaluate", title=f"This roster satisfies {sum(sat)} of {m} rules", dur=3.4, still=True)
        for i in bad:
            s.pointer(f"pb{i}", f"c{i}", "all three false", side="bottom", style="red")
            lits = ", ".join(f"{lit_txt(l)} is false" for l in CL[i])
            s.step(f"{inst.ids[i]} (<i>{inst.rules[i]}</i>) fails because {lits}. "
                   f"Exactly 1 of the 8 coin patterns on these three nurses does this.", dur=4.0)
            s.remove(f"pb{i}")


rng = Lcg(SEED)
x, k = max_3cnf_random(n, CL, rng, on_step=hook)
E = expected_satisfied(CL)
s.step(f"By linearity of expectation, each rule holds with probability 7/8, so on average "
       f"{m} × 7/8 = <b>{E:.2f}</b> rules hold, whatever the rules are.",
       phase="Expectation", title=f"E[satisfied] = 7m/8 = {E:.2f}", dur=3.8)

hist = repeated_runs(n, CL, rng, TRIALS)
ks = [i for i, c in enumerate(hist) if c]
mx = max(hist)
BW, BASE = 150, 560
s.label("hl", row_x(len(ks), 0, BW, 20) - 16, BASE - 22, f"{TRIALS} runs", size=14, weight=700, anchor="end")
for j, kk in enumerate(ks):
    h = 52 + 72 * hist[kk] / mx
    s.box(f"bar{kk}", row_x(len(ks), j, BW, 20), BASE - h, str(hist[kk]), sub=f"{kk} rules hold", w=BW, h=h,
          style="done" if kk == m else ("blue" if kk == k else "default"))
avg = sum(i * c for i, c in enumerate(hist)) / TRIALS
s.count(satisfied=f"{k}/{m}", average=f"{avg:.3f}")
s.step(f"Repeat with {TRIALS} more coin rounds: bars count runs by rules satisfied (blue: our first roster's {k}). The average is "
       f"<b>{avg:.3f}</b>, close to the predicted {E:.2f}. Just {hist[ks[0]]} runs fell to {ks[0]}.",
       phase="Many runs", title=f"{TRIALS} runs: average {avg:.3f} rules", dur=4.4, still=True)

ox, ok = optimum(n, CL)
for v in range(n):
    s.set(V[v], text=f"{V[v]} = {'T' if ox[v] else 'F'}", sub="works" if ox[v] else "off",
          style="blue" if ox[v] else "default")
for i, good in enumerate(satisfied(CL, ox)):
    s.set(f"c{i}", style="done" if good else "red")
s.counters.clear()
s.count(this_run=k, optimum=ok, expected=f"{E:.2f}")
s.step(f"For checking: all 2^{n} = {2 ** n} rosters by brute force. The best has {', '.join(V[v] for v in range(n) if ox[v])} "
       f"working and satisfies <b>{ok}/{m}</b>, so the optimum is {ok}.",
       phase="Exact check", title=f"Brute-force optimum: {ok} of {m}", dur=4.0)

s.count(this_run=k, optimum=ok, expected=f"{E:.2f}", ratio=f"{ok / E:.3f}")
s.step(f"Optimum {ok} ÷ expected {E:.2f} = <b>{ok / E:.3f}</b>: the guaranteed 8/7, met exactly since all rules can hold (this run: {ok}/{k} = "
       f"{ok / k:.3f}). Each run takes <b>O(n + m)</b> time, so in practice keep the best of several runs.",
       phase="Done", title="A randomized 8/7-approximation", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
