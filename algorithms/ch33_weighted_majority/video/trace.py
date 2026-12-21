"""Animation trace for WEIGHTED-MAJORITY, driven by the real implementation's hook.
Top: the four experts with today's call, weight and a weight bar; right: the weighted vote.
Bottom: the 15-day timeline of actual moves and the algorithm's calls."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from weighted_majority import GAMMA, load, mistake_bound, weighted_majority  # noqa: E402

names, calls, outcomes = load(HERE.parent / "data" / "klci_calls.csv")
n, T = len(names), len(outcomes)
rounds = []
res = weighted_majority(calls, outcomes, GAMMA, on_step=lambda ev, info: rounds.append(info))
FULL = {"QUANT": "in-house quant model", "BANK_A": "bank research desk A", "BANK_B": "bank research desk B",
        "BANK_C": "bank research desk C"}

RY, RH, RG = 118, 50, 14
BAR_X, BAR_W = 470, 330


def ry(i):
    return RY + i * (RH + RG)


def arrow(c):
    return "▲ up" if c == "U" else "▼ down"


s = Scene("Weighted majority")
s.label("h1", 205, RY - 12, "today's call", size=13, weight=700, anchor="middle", style="muted")
s.label("h2", 365, RY - 12, "weight", size=13, weight=700, anchor="middle", style="muted")
s.label("h3", BAR_X, RY - 12, "trust (weight bar)", size=13, weight=700, style="muted")
s.label("h4", 880, RY - 12, "wrong so far", size=13, weight=700, anchor="middle", style="muted")
for i, nm in enumerate(names):
    s.label(f"n{i}", 40, ry(i) + 22, nm, size=16, weight=800)
    s.label(f"nf{i}", 40, ry(i) + 41, FULL[nm], size=11, style="muted")
    s.box(f"c{i}", 160, ry(i), "–", w=90, h=RH, style="muted")
    s.box(f"w{i}", 310, ry(i), "1.000", w=110, h=RH)
    s.rect(f"bar{i}", BAR_X, ry(i) + 7, BAR_W, RH - 14, style="blue")
    s.box(f"e{i}", 845, ry(i), "0", w=70, h=RH)
TX0, TW, TG, TY = 150, 64, 8, 410
s.label("ta", TX0 - 12, TY + 32, "KLCI actual", size=13, weight=700, anchor="end")
s.label("tm", TX0 - 12, TY + 32 + 62, "majority call", size=13, weight=700, anchor="end", style="blue")
for t in range(T):
    x = TX0 + t * (TW + TG)
    s.box(f"a{t}", x, TY, "?", w=TW, h=50, style="muted")
    if t in (0, 4, 9, 14):
        s.label(f"dl{t}", x + TW / 2, TY - 8, f"day {t + 1}", size=12, weight=700, anchor="middle", style="muted")
    s.box(f"p{t}", x, TY + 62, "", w=TW, h=50, style="muted")
s.count(day=0, mistakes=0)
s.step("Four analysts call the <b>FBM KLCI</b> up or down every morning. Nobody knows yet who is good. Can we combine "
       "their calls and do <b>almost as well as the best one</b>, learning as we go?",
       phase="Problem", title="Combine analysts' daily market calls", dur=4.2, still=True)

s.label("vt", 1000, RY - 12, "weighted vote", size=13, weight=700, style="muted")
s.box("vu", 980, ry(0), "", sub="up weight", w=120, h=RH, style="blue")
s.box("vd", 1110, ry(0), "", sub="down weight", w=120, h=RH, style="blue")
s.box("vo", 1045, ry(1) + 6, "", sub="majority call", w=120, h=RH, style="active")
s.label("rule", 1105, ry(3) + 6, f"wrong expert: weight × (1 − γ),  γ = {GAMMA}", size=13, anchor="middle",
        style="red")
s.hide("vu", "vd", "vo")
s.step(f"WEIGHTED-MAJORITY gives every analyst weight 1. Each day it sides with the heavier group; after the close, "
       f"every analyst who was wrong loses a quarter of their weight (γ = {GAMMA}).",
       phase="Plan", title="Trust is a weight; mistakes shrink it", dur=3.8)


def show_vote(rd):
    t = rd["t"]
    for i in range(n):
        s.set(f"c{i}", text=arrow(calls[i][t]), style="blue" if calls[i][t] == rd["o"] else "default")
        s.set(f"w{i}", text=f"{rd['before'][i]:.3f}", style="default")
        s.set(f"bar{i}", w=max(4, BAR_W * rd["before"][i]), style="blue")
    s.show("vu", "vd", "vo")
    s.set("vu", text=f"{rd['up']:.3f}", style="chosen" if rd["o"] == "U" else "default")
    s.set("vd", text=f"{rd['down']:.3f}", style="chosen" if rd["o"] == "D" else "default")
    s.set("vo", text=arrow(rd["o"]), style="active")
    s.set(f"p{t}", text="▲" if rd["o"] == "U" else "▼", style="active")


def reveal(rd):
    t = rd["t"]
    s.set(f"a{t}", text="▲" if rd["r"] == "U" else "▼", style="done")
    s.set(f"p{t}", style="done" if rd["o"] == rd["r"] else "red")
    for i in range(n):
        wrong = calls[i][t] != rd["r"]
        s.set(f"c{i}", style="red" if wrong else "done")
        s.set(f"w{i}", text=f"{rd['after'][i]:.3f}", style="red" if wrong else "default")
        s.set(f"bar{i}", w=max(4, BAR_W * rd["after"][i]), style="red" if wrong else "blue")
        s.set(f"e{i}", text=str(rd["em"][i]))
    s.set("vo", style="done" if rd["o"] == rd["r"] else "red")
    s.count(day=t + 1, mistakes=rd["m"])


def calm():
    for i in range(n):
        s.set(f"bar{i}", style="blue")
        s.set(f"w{i}", style="default")


for rd in rounds:
    t = rd["t"]
    day = t + 1
    wrong = [names[i] for i in range(n) if calls[i][t] != rd["r"]]
    hit = rd["o"] == rd["r"]
    if day <= 3:
        show_vote(rd)
        s.count(day=day, mistakes=rd["m"] - (0 if hit else 1))
        side = "up" if rd["o"] == "U" else "down"
        s.step(f"Day {day}: the weights calling {side} add to <b>{max(rd['up'], rd['down']):.3f}</b> against "
               f"{min(rd['up'], rd['down']):.3f}, so the algorithm calls <b>{side}</b>.",
               phase=f"Day {day}", title="Vote with the weights", dur=2.8)
        reveal(rd)
        s.step(f"The KLCI went <b>{'up' if rd['r'] == 'U' else 'down'}</b>: "
               + ("the call was right. " if hit else "the call was <b>wrong</b>. ")
               + f"Wrong analysts ({', '.join(wrong)}) are multiplied by 0.75.",
               phase=f"Day {day}", title="Reveal and penalise", dur=3.0, still=(day == 3))
        calm()
    elif day <= 8:
        show_vote(rd)
        reveal(rd)
        if day == 4:
            msg = ("Day 4: QUANT makes its only mistake, but the three bank desks happen to be right. "
                   "Its weight drops to 0.750.")
        elif day == 5:
            msg = ("Day 5: the three banks still outweigh QUANT (" + f"{rd['down']:.3f} vs {rd['up']:.3f}"
                   + ") and all call down. The market rises: a <b>mistake</b>, and the banks pay for it.")
        elif day == 8:
            msg = (f"Day 8: the banks' combined weight {rd['up']:.3f} still beats QUANT's {rd['down']:.3f}, one last "
                   f"time. Another mistake: total <b>{rd['m']}</b>. After this, QUANT outweighs them.")
        else:
            msg = f"Day {day}: " + ("correct call. " if hit else "a mistake. ") + \
                  (f"Wrong: {', '.join(wrong)}." if wrong else "Every analyst was right.")
        s.step(msg, phase=f"Day {day}", title="Learning whom to trust", dur=3.2, still=(day == 8))
        calm()
    else:
        show_vote(rd)
        reveal(rd)
        calm()

s.set("vo", style="done")
s.step(f"Days 9 to 15: QUANT's weight ({res.weights[0]:.3f}) now beats the three banks together, so the majority "
       f"call simply follows the best analyst and makes <b>no further mistakes</b>.",
       phase="Days 9-15", title="Fast-forward: following the best", dur=3.6)

best = min(res.expert_mistakes)
bound = mistake_bound(best, n, GAMMA)
for i in range(n):
    s.set(f"e{i}", style="done" if res.expert_mistakes[i] == best else "default")
s.count(day=T, mistakes=res.mistakes)
s.step(f"Over 15 days: algorithm <b>{res.mistakes} mistakes</b>, best analyst {best}, banks "
       f"{', '.join(str(k) for k in res.expert_mistakes[1:])}. Guarantee for any sequence: "
       f"m ≤ 2(1+γ)m* + 2 ln n / γ = <b>{bound:.2f}</b>.",
       phase="Done", title="Close to the best expert, without knowing it in advance", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
