"""Animation trace for the hiring problem, driven by the real implementation's hook.
Row: candidates in arrival order. Below: the contractor history (each hire), later a histogram
of hires over 10,000 random shuffles."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from hiring_problem import (HIRE_COST, INTERVIEW_COST, LCG, SEED, fixed4, harmonic, hire_assistant,  # noqa: E402
                            randomized_hire_assistant, simulate, load)

cands = load(HERE.parent / "data" / "candidates.csv")
names = [c for c, _ in cands]
scores = [sc for _, sc in cands]
n, W, Y = len(cands), 124, 130
HY, HW = 330, 124                       # contractor history row

s = Scene("The hiring problem")
for i, (nm, sc) in enumerate(cands):
    s.box(f"c{i}", row_x(n, i, W), Y, sc, sub=nm, w=W, h=70)
s.label("hist_t", row_x(n, 0, W), HY - 18, "Contractor history (each switch costs RM 3,000)", size=15, weight=700,
        style="blue")
s.count(interviews=0, hires=0, cost="RM 0")
s.step("A fintech hires a contract developer via an agency. Each CV shows a skill score. The firm "
       "<b>always switches to a better candidate</b>: RM 200 per interview, RM 3,000 per switch.",
       phase="Problem", title="Hire the best developer seen so far", dur=3.6, still=True)

state = {"hires": 0, "interviews": 0, "pos": list(range(n)), "hist": [], "best": None}


def cost():
    return f"RM {state['interviews'] * INTERVIEW_COST + state['hires'] * HIRE_COST:,}"


def play(events, run, phase, title, show_skips):
    """Replay one HIRE-ASSISTANT run; pos maps arrival slot -> candidate index."""
    pos = state["pos"]
    for idx, (ev, i, prev) in enumerate(events):
        cid = f"c{pos[i]}"
        if ev == "interview":
            state["interviews"] += 1
            s.set(cid, style="active")
            s.pointer("ip", cid, "interview", side="top")
            nxt = events[idx + 1] if idx + 1 < len(events) else None
            if not (nxt and nxt[0] == "hire" and nxt[1] == i):          # not hired
                if show_skips:
                    cur = pos[state["best"]]
                    s.count(interviews=state["interviews"], hires=state["hires"], cost=cost())
                    s.step(f"{names[pos[i]]} ({scores[pos[i]]}) is not better than {names[cur]} ({scores[cur]}): "
                           "interview only, no switch.", phase=phase, title=title, dur=1.7)
                s.set(cid, style="default")
            continue
        state["hires"] += 1
        if prev is not None:
            s.set(f"c{pos[prev]}", style="muted")
        s.set(cid, style="chosen")
        k = len(state["hist"])
        hid = f"h{run}_{k}"
        state["hist"].append(hid)
        s.box(hid, row_x(n, k, HW), HY, scores[pos[i]], sub=names[pos[i]], w=HW, h=60, style="chosen")
        if k:
            s.set(state["hist"][k - 1], style="muted")
        s.count(interviews=state["interviews"], hires=state["hires"], cost=cost())
        better = "" if prev is None else f" beats {names[pos[prev]]} ({scores[pos[prev]]})"
        first = " The first candidate is always hired." if prev is None else ""
        s.step(f"<b>{names[pos[i]]}</b> ({scores[pos[i]]}){better}: switch. Hire number <b>{state['hires']}</b>.{first}",
               phase=phase, title=title, dur=1.9, still=(run == 0 and state["hires"] == 4))
        state["best"] = i
    s.remove("ip")


# ---- run 1: agency order (weaker CVs first)
events = []
r1 = hire_assistant(scores, on_step=lambda ev, i, prev: events.append((ev, i, prev)))
play(events, 0, "Agency order", "Agency order: interview one by one", True)
s.count(interviews=state["interviews"], hires=state["hires"], cost=cost())
s.step(f"The agency sent weaker CVs first, so the firm switched <b>{r1.hires} times out of {n}</b>: "
       f"<b>{cost()}</b>. In the worst order (increasing quality) every candidate is hired.",
       phase="Agency order", title="Agency order: many costly switches", dur=3.4)

# ---- run 2: shuffle first (RANDOMIZED-HIRE-ASSISTANT)
rng = LCG(SEED)
order, _ = randomized_hire_assistant(scores, LCG(SEED))
for i in range(n):
    s.set(f"c{i}", style="default")
for hid in state["hist"]:
    s.remove(hid)
state.update(hires=0, interviews=0, hist=[], pos=order, best=None)
for slot, k in enumerate(order):
    s.set(f"c{k}", x=row_x(n, slot, W), style="blue")
s.count(interviews=0, hires=0, cost="RM 0")
s.step("RANDOMIZED-HIRE-ASSISTANT: first <b>shuffle the CVs</b> (RANDOMLY-PERMUTE, seed 2021). Now no agency "
       "can force a bad order on us.", phase="Shuffle", title="Randomize the order first", dur=3.4)
for k in range(n):
    s.set(f"c{k}", style="default")

events = []
order2, r2 = randomized_hire_assistant(scores, rng, on_step=lambda ev, i, prev: events.append((ev, i, prev)))
assert order2 == order
play(events, 1, "Shuffled", "Same rule, shuffled order", False)
s.count(interviews=state["interviews"], hires=state["hires"], cost=cost())
skipped = [names[order[i]] for i in range(n) if i not in r2.hired]
s.step(f"Every other candidate ({', '.join(skipped[:3])}, …) falls short of the current best. Only "
       f"<b>{r2.hires} switches, {cost()}</b>.", phase="Shuffled", title="Same rule, shuffled order", dur=3.4,
       still=True)

# ---- run 3: simulation histogram
total, hist = simulate(n, 10000, rng)
for hid in state["hist"]:
    s.remove(hid)
s.hide("hist_t")
for k in range(n):
    s.set(f"c{k}", style="muted")
BASE, MAXH, BW = 520, 200, 110
mx = max(hist)
for k in range(1, n + 1):
    h = max(4, round(MAXH * hist[k] / mx))
    x = row_x(n, k - 1, BW, gap=24)
    s.box(f"bar{k}", x, BASE - h, "", w=BW, h=h, style="blue")
    s.label(f"bv{k}", x + BW / 2, BASE - h - 8, f"{hist[k]:,}", size=14, weight=700, anchor="middle")
    s.label(f"bx{k}", x + BW / 2, BASE + 20, f"{k} hire{'s' if k > 1 else ''}", size=13, anchor="middle", style="muted")
s.label("sim_t", row_x(n, 0, BW, gap=24), 262, "10,000 shuffles of 8 candidates: how many hires?", size=15, weight=700,
        style="blue")
s.counters.clear()
s.count(trials="10,000", average=fixed4(total, 10000), theory=f"{harmonic(n):.4f}")
s.step(f"Repeat with 10,000 seeded shuffles. Candidate i is hired only if it is the best of the first i: "
       f"probability <b>1/i</b>. Expected hires = <b>H₈ = {harmonic(n):.4f}</b>; we measured <b>{fixed4(total, 10000)}</b>.",
       phase="Analyse", title="Expected hires = H_n ≈ ln n", dur=4.2, still=True)
for k in (2, 3):
    s.set(f"bar{k}", style="chosen")
s.step(f"Most runs need just <b>2 or 3 switches</b>; 8 switches never happened (chance 1/8! = 1/40,320). "
       f"With 100 candidates the average is still only about 5.2 (H₁₀₀ = {harmonic(100):.2f}).",
       phase="Analyse", dur=3.6)
exp_cost = n * INTERVIEW_COST + HIRE_COST * harmonic(n)
s.set("bar2", style="blue")
s.set("bar3", style="blue")
s.step(f"Done. Worst case: RM {n * (INTERVIEW_COST + HIRE_COST):,}. Shuffling first gives an <b>expected cost of "
       f"RM {exp_cost:,.0f}</b> for <i>any</i> agency order: <b>O(c_i·n + c_h·ln n)</b>.",
       phase="Done", title="Randomizing caps the expected cost", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
