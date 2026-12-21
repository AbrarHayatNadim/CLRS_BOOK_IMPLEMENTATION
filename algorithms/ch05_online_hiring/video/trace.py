"""Animation trace for ONLINE-MAXIMUM (secretary problem), driven by the real implementation's hook.
Top: 10 rent offers arriving one a day (unseen offers show '?'). Bottom: the benchmark, later the
simulated success rate for every cutoff k."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from online_hiring import LCG, SEED, best_k, fixed4, load, online_maximum, simulate, success_probability  # noqa: E402

offers = load(HERE.parent / "data" / "offers.csv")
rents = [r for _, r in offers]
n, W, Y = len(offers), 106, 140
k = best_k(n)

s = Scene("Online hiring (secretary problem)")
for i, (t, r) in enumerate(offers):
    s.box(f"o{i}", row_x(n, i, W), Y, "?", sub=f"day {i + 1}", w=W, h=70, style="muted")
s.count(day=0, benchmark="–")
s.step("A landlord gets <b>one rent offer a day for 10 days</b>. Each tenant wants an answer on the spot; a refused "
       "tenant rents elsewhere. Goal: accept the <b>single best offer</b> without seeing the future.",
       phase="Problem", title="Accept the best offer, online", dur=4.2, still=True)

s.rect("obs", row_x(n, 0, W) - 8, Y - 30, k * (W + 12) - 12 + 16, 112, style="blue", label="observe only")
s.label("rule", 640, 300, f"Rule: reject the first k = ⌊n/e⌋ = ⌊{n / math.e:.2f}⌋ = {k} offers, remember the best; "
        "then accept the first offer that beats it", size=16, anchor="middle", style="blue")
s.step(f"ONLINE-MAXIMUM: spend the first <b>k = {k}</b> days only learning what a good offer looks like, then "
       "<b>leap</b> at the first offer better than everything seen.", phase="Plan", title="Learn first, then leap",
       dur=3.6)

s.box("bench", 640 - 110, 340, "–", sub="benchmark = best of the first 3", w=220, h=74, style="blue")
events = []
acc = online_maximum(k, rents, on_step=lambda ev, i, best: events.append((ev, i, best)))
for ev, i, best in events:
    oid = f"o{i}"
    s.set(oid, text=f"{rents[i]:,}", sub=offers[i][0])
    s.pointer("today", oid, f"day {i + 1}", side="top", style="active")
    if ev == "observe":
        s.set(oid, style="blue")
        s.set("bench", text=f"RM {int(best):,}")
        s.count(day=i + 1, benchmark=f"RM {int(best):,}")
        why = ("The first offer sets the benchmark." if i == 0 else
               "Higher: the benchmark rises." if best == rents[i] else "Lower: the benchmark stays.")
        s.step(f"Day {i + 1}: {offers[i][0]} offers <b>RM {rents[i]:,}</b>. Observe only, never accept. {why}",
               phase="Observe", title="Observe without accepting", dur=2.6)
    elif ev == "consider":
        s.set(oid, style="active")
        if i != acc:
            s.count(day=i + 1)
            s.step(f"Day {i + 1}: RM {rents[i]:,} does not beat the benchmark RM {int(best):,}: <b>refuse</b>; "
                   f"{offers[i][0]} rents elsewhere.", phase="Leap", title="Wait for an offer above the benchmark",
                   dur=2.7)
            s.set(oid, style="muted")
    else:
        s.set(oid, style="chosen")
        s.set("bench", style="default")
        s.count(day=i + 1)
        s.step(f"Day {i + 1}: <b>RM {rents[i]:,}</b> beats every earlier offer. <b>Accept {offers[i][0]}</b> and stop.",
               phase="Leap", title="Accept the first offer that beats the benchmark", dur=3.0, still=True)
s.remove("today")
for i in range(acc + 1, n):
    s.set(f"o{i}", text=f"{rents[i]:,}", sub=offers[i][0], style="muted")
s.set(f"o{acc}", style="done")
s.step(f"Hindsight: the remaining tenants offered {', '.join(f'{r:,}' for r in rents[acc + 1:])}. RM {rents[acc]:,} "
       f"was the <b>best of all 10</b>. Here the rule won, but it can miss: e.g. when the best offer comes in the "
       "first 3 days.", phase="Check", title="Was it the best?", dur=4.4)

# ---- how good is the rule? simulation for every k
wins = simulate(n, 10000, LCG(SEED))
s.hide("obs", "rule", "bench", *[f"o{i}" for i in range(n)])
BASE, MAXH, BW = 520, 260, 90
s.label("ct", row_x(n, 0, BW, gap=22), 168, "Chance of picking the best of 10, by cutoff k (10,000 random orders)",
        size=15, weight=700, style="blue")
for kk in range(n):
    x = row_x(n, kk, BW, gap=22)
    h = round(MAXH * wins[kk] / 10000 / 0.45)
    s.box(f"b{kk}", x, BASE - h, "", w=BW, h=h, style="chosen" if kk == k else "blue")
    s.label(f"bv{kk}", x + BW / 2, BASE - h - 26, f"{100 * wins[kk] / 10000:.1f}%", size=14, weight=700,
            anchor="middle")
    s.label(f"bt{kk}", x + BW / 2, BASE - h - 8, f"exact {100 * success_probability(kk, n):.1f}%", size=11,
            anchor="middle", style="muted")
    s.label(f"bx{kk}", x + BW / 2, BASE + 20, f"k = {kk}", size=13, anchor="middle", style="muted")
eh = round(MAXH / math.e / 0.45)
s.rect("inv_e", row_x(n, 0, BW, gap=22) - 10, BASE - eh - 1, n * (BW + 22) - 22 + 20, 2, style="red")
s.label("inv_e_t", row_x(n, 0, BW, gap=22) - 14, BASE - eh + 5, "1/e", size=13, weight=700, anchor="end", style="red")
s.counters.clear()
s.count(trials="10,000", **{"k = 3": fixed4(wins[k], 10000)})
s.step(f"Over 10,000 seeded random orders, k = {k} picks the best <b>{100 * wins[k] / 10000:.1f}%</b> of the time "
       f"(exact {100 * success_probability(k, n):.2f}%). Too small a k leaps too early; too large a k lets the best go by.",
       phase="Analyse", title="Why k = n/e?", dur=4.2, still=True)
s.step(f"The curve is flat at the top: k = 3 and k = 4 are tied within noise (exact 39.87% vs 39.83%). As n grows, the "
       f"best k tends to n/e and the success rate to <b>1/e ≈ 36.8%</b> (n = 100: exact {100 * success_probability(36, 100):.1f}%).",
       phase="Analyse", dur=4.0)
for kk in range(n):
    s.set(f"b{kk}", style="muted" if kk != k else "done")
s.step(f"Done. Observing {k} offers and then leaping got the landlord <b>RM {rents[acc]:,} from {offers[acc][0]}</b>, the "
       "best offer, in one Θ(n) pass. The rule guarantees at least a <b>1/e</b> chance in random order.",
       phase="Done", title="Learn first, then leap", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
