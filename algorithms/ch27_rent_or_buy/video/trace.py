"""Animation trace for rent-or-buy: a day-by-day online run of BREAK-EVEN (via the implementation's hook) on a
14-day project, the adversary's worst case, the worst-case ratio of every buying day, and the past projects."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from rent_or_buy import break_even_day, load, opt_cost, run_break_even, worst_ratio  # noqa: E402

cfg = load(HERE.parent / "data" / "gpu_projects.json")
r, B = cfg["rent_per_day"], cfg["buy_price"]
T = break_even_day(r, B)
DAYS, DW, DY = 20, 52, 300
s = Scene("Rent or buy")


def dx(day):
    return row_x(DAYS, day - 1, DW, gap=6)


s.box("rent", 330, 130, f"RM {r} / day", sub="rent a GPU server", w=260, h=90, style="blue")
s.box("buy", 690, 130, f"RM {B:,}", sub="buy it once", w=260, h=90, style="chosen")
for d in range(1, DAYS + 1):
    s.box(f"d{d}", dx(d), DY, "?", sub=str(d), w=DW, h=60, style="muted")
s.label("dl", 640, DY + 100, "Project days: the length is unknown until the project ends", size=16, anchor="middle",
        style="muted", weight=700)
s.step("A team needs a GPU server for a project of <b>unknown length</b>. Each morning they only learn that one more day "
       "is needed. Rent at RM 400 a day, or buy for RM 4,000?", phase="Problem",
       title="Rent or buy a GPU server without knowing the future", dur=4.4, still=True)
s.set("dl", text="R = rent RM 400  ·  B = buy RM 4,000  ·  ✓ = already owned, free")
s.step(f"<b>BREAK-EVEN</b> rule: keep renting while the rent paid stays below the price, then buy on day "
       f"⌈{B:,}/{r}⌉ = <b>{T}</b>.", phase="Plan", title="The break-even rule", dur=3.2)

project = next(p for p in cfg["projects"] if p["days"] == 14)
D = project["days"]
log = []
run_break_even(D, r, B, on_step=lambda day, action, paid: log.append((day, action, paid)))
show = {1: 2.8, 2: 2.2, 4: 2.4, 7: 2.2, 9: 2.8, 10: 3.4, 12: 2.4, D: 3.4}
for day, action, paid in log:
    txt, st = {"rent": ("R", "blue"), "buy": ("B", "chosen"), "own": ("✓", "done")}[action]
    s.set(f"d{day}", text=txt, style=st)
    s.count(day=day, paid=paid, hindsight=opt_cost(day, r, B))
    if day not in show:
        continue
    if day == 1:
        cap = f"Day 1: rent. Paid RM {paid:,}; with hindsight a 1-day project costs the same."
    elif day == 2:
        cap = "Day 2: the project is still running. Buying now would only pay off if it lasts 10 days or more: rent again."
    elif day == 7:
        cap = f"Day 7: RM {paid:,} paid. Every rented day so far matches hindsight exactly; the risk is a long project."
    elif day == 12:
        cap = "Days 11 and 12: the server is owned, so extra days cost nothing. Renting would have cost RM 400 each."
    elif day == 4:
        cap = f"Days 2 to 4: still renting. Paid RM {paid:,}, exactly what hindsight would pay so far."
    elif day == 9:
        cap = f"Day 9: paid RM {paid:,} in rent. One more rented day would reach the price of the server."
    elif day == 10:
        cap = f"Day {T}: rent paid would hit RM {B:,}, so <b>buy</b>. Total RM {paid:,}: the hedge is now in place."
    else:
        cap = (f"The <i>{project['name']}</i> ends after {D} days: owned days are free. Paid <b>RM {paid:,}</b>; "
               f"with hindsight, buying on day 1 costs RM {opt_cost(D, r, B):,}: ratio {paid / opt_cost(D, r, B):.1f}.")
    s.step(cap, phase=f"Day {day}", title=f"Online run: {project['name']}", dur=show[day], still=(day == T))
for d in range(T + 1, D + 1):
    s.set(f"d{d}", style="muted", text="")
s.set(f"d{T}", style="red")
s.pointer("worst", f"d{T}", "adversary ends here", side="top", style="red")
wr = worst_ratio(T, r, B)
s.count(day=T, paid=(T - 1) * r + B, hindsight=B)
s.step(f"The worst case: the project ends on the day we buy. Paid {T - 1}·400 + 4,000 = <b>RM {(T - 1) * r + B:,}</b>, "
       f"hindsight RM {B:,}: ratio <b>{float(wr):.1f}</b> = 2 − r/B. Any other ending is no worse.",
       phase="Adversary", title="The worst case for break-even", dur=4.0)

# Worst-case ratio of every possible buying day
s.remove("worst")
s.hide(*[f"d{d}" for d in range(1, DAYS + 1)], "dl", "rent", "buy")
s.counters = {}
BASE, SCALE, CAP = 520, 52, 6.0
for t in range(1, DAYS + 1):
    w = float(worst_ratio(t, r, B))
    h = min(w, CAP) * SCALE
    st = "done" if t == T else ("red" if w >= 3 else "default")
    s.box(f"bar{t}", dx(t), BASE - h, "", w=DW, h=h, style=st)
    s.label(f"bv{t}", dx(t) + DW / 2, BASE - h - 8, f"{w:.1f}" if w < 10 else f"{w:.0f}", size=13, anchor="middle",
            weight=800 if t == T else 600, style="done" if t == T else None)
    s.label(f"bt{t}", dx(t) + DW / 2, BASE + 20, str(t), size=13, anchor="middle", weight=700, style="muted")
s.label("bx", 640, BASE + 44, "buy on day t", size=14, anchor="middle", weight=700, style="muted")
s.label("by", 40, 140, "worst-case cost ÷ hindsight cost (bars capped at 6)", size=15, weight=800, style="muted")
s.step(f"Every rule is 'buy on day t', and an adversary can end the project on that day. Buying early or late is "
       f"punished; day <b>{T}</b> gives the smallest worst case, <b>{float(wr):.1f}</b>. No deterministic rule does better.",
       phase="All rules", title="Worst-case ratio of each buying day", dur=4.6, still=True)

# Past projects
s.hide(*[f"{p}{t}" for p in ("bar", "bv", "bt") for t in range(1, DAYS + 1)], "bx", "by")
cols = ["always rent", "buy now", "break-even", "hindsight", "BE ÷ hindsight"]
CW, X0 = 150, 330
for j, c in enumerate(cols):
    s.label(f"ch{j}", X0 + j * (CW + 10) + CW / 2, 128, c, size=15, anchor="middle", weight=800,
            style="done" if c == "break-even" else "muted")
worst = [0.0, 0.0, 0.0]
for i, p in enumerate(cfg["projects"]):
    d = p["days"]
    y = 145 + 62 * i
    costs = [d * r, B, run_break_even(d, r, B), opt_cost(d, r, B)]
    worst = [max(w, c / costs[3]) for w, c in zip(worst, costs)]
    s.label(f"pn{i}", 40, y + 33, f"{p['name']} ({d} d)", size=15, weight=700)
    for j, c in enumerate(costs):
        s.box(f"pc{i}{j}", X0 + j * (CW + 10), y, f"{c:,}", w=CW, h=50,
              style="done" if (j < 3 and c == costs[3]) else ("blue" if j == 3 else "default"))
    s.box(f"pr{i}", X0 + 4 * (CW + 10), y, f"{costs[2] / costs[3]:.2f}×", w=CW, h=50,
          style="done" if costs[2] == costs[3] else "active")
yw = 145 + 62 * 5 + 10
s.label("wl", 40, yw + 33, "worst ratio", size=15, weight=800)
for j in range(3):
    s.box(f"wr{j}", X0 + j * (CW + 10), yw, f"{worst[j]:.2f}×", w=CW, h=50, style="done" if j == 2 else "red")
s.step("On five past projects (green = matched hindsight), break-even is never worse than <b>1.9×</b> the hindsight "
       "cost; always renting reaches 4× and buying at once 3.33×. It is the safe rule when the future is unknown.",
       phase="Done", title="Break-even on past projects", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
