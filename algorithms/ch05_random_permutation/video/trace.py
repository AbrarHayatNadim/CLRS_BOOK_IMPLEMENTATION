"""Animation trace for RANDOMLY-PERMUTE, driven by the real implementation's hook.
Top: the 6 branches being shuffled in place. Bottom: order counts for 120,000 shuffles of 4 items,
Fisher-Yates (left) against the biased naive swap (right)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from random_permutation import (CHI2_CRIT_X100, LCG, SEED, chi_square_x100, count_orders, fmt2, load,  # noqa: E402
                                naive_permute, randomly_permute)

branches = load(HERE.parent / "data" / "branches.csv")
n, W, Y = len(branches), 150, 140
FULL = {c: b for c, b in branches}

s = Scene("Random permutation (Fisher-Yates)")
for i, (code, name) in enumerate(branches):
    s.box(code, row_x(n, i, W), Y, code, sub=name, w=W, h=70)
s.count(swaps=0)
s.step("An audit team visits <b>6 branches</b> unannounced. The visiting order must be unpredictable: "
       "every one of the <b>6! = 720 orders</b> equally likely.",
       phase="Problem", title="A fair, unpredictable audit order", dur=3.4, still=True)

s.rect("fixed", row_x(n, 0, W) - 8, Y - 12, 0, 94, style="done", label="")
s.rect("pool", row_x(n, 0, W) - 8, Y - 12, n * (W + 12) - 12 + 16, 94, style="blue")
from math import factorial  # noqa: E402
for k in range(n + 1):
    s.box(f"poss{k}", row_x(n + 1, k, 120), 330, f"{factorial(n - k):,}",
          sub="start" if k == 0 else f"after {k} fixed", w=120, h=64, style="muted")
s.label("poss_t", row_x(n + 1, 0, 120), 318, "Orders still possible, each equally likely", size=15, weight=700,
        style="blue")
s.set("poss0", style="blue")
s.step("RANDOMLY-PERMUTE fills the order one position at a time. Position i gets a random branch from the "
       "<b>ones not yet placed</b> (blue): j = RANDOM(i, n), then swap.",
       phase="Plan", title="Fix one position at a time", dur=3.2)

pos = [c for c, _ in branches]           # which branch sits in each slot
events = []
order = list(branches)
rng = LCG(SEED)
randomly_permute(order, rng, on_step=lambda ev, i, j: events.append((i, j)))

DETAIL = {0, 1}
for i, j in events:
    left = n - i
    a, b = pos[i], pos[j]
    s.set("pool", x=row_x(n, i, W) - 8, w=left * (W + 12) - 12 + 16)
    s.pointer("pi", a, f"i = {i + 1}", side="top", style="blue")
    s.pointer("pj", b, f"j = {j + 1}", side="bottom", style="active")
    s.set(b, style="active")
    if i in DETAIL:
        s.step(f"Position {i + 1}: RANDOM({i + 1}, {n}) picks slot <b>{j + 1}</b> out of the {left} remaining, "
               f"so <i>{FULL[b]}</i> goes {['first', 'second'][i]}. Each remaining branch had chance 1/{left}.",
               phase=f"i = {i + 1}", title="Pick from the unplaced branches", dur=3.0, still=(i == 0))
    pos[i], pos[j] = pos[j], pos[i]
    s.set(b, x=row_x(n, i, W), style="done")
    if a != b:
        s.set(a, x=row_x(n, j, W))
    s.set("fixed", w=(i + 1) * (W + 12) - 12 + 16, label="")
    s.set("pool", x=row_x(n, min(i + 1, n - 1), W) - 8, w=max(left - 1, 0) * (W + 12) - 12 + 16)
    s.pointer("pi", b, f"i = {i + 1}", side="top", style="blue")
    s.pointer("pj", a, f"j = {j + 1}" if a != b else "", side="bottom", style="active")
    s.count(swaps=i + 1)
    s.set(f"poss{i}", style="default")
    s.set(f"poss{i + 1}", style="blue")
    if i in DETAIL:
        s.step(f"Swap: <b>{b}</b> is now fixed in position {i + 1}; {a} moves to slot {j + 1} and stays in the pool.",
               title="Swap it into place", dur=2.4)
    elif i == n - 1:
        s.step(f"Position {n}: only {b} is left, so RANDOM({n}, {n}) = {n}. The order is complete after <b>n = {n} "
               f"swaps</b>.", phase=f"i = {i + 1}", title="Swap it into place", dur=2.4)
    else:
        what = "a self-swap: it stays" if a == b else f"swap with {a}"
        s.step(f"Position {i + 1}: RANDOM({i + 1}, {n}) = {j + 1}, so <b>{b}</b> is next ({what}).",
               phase=f"i = {i + 1}", title="Swap it into place", dur=2.4)
s.remove("pi", "pj", "pool")
s.set("fixed", label="")
s.step(f"Audit order: <b>{' → '.join(pos)}</b>. Each of the 720 orders had probability exactly 1/720: "
       "6 × 5 × 4 × 3 × 2 × 1 equally likely choice sequences, one per order.",
       phase="Shuffled", title="The audit order", dur=3.6, still=True)

# ---- fairness test
trials = 120000
fy = list(count_orders(randomly_permute, 4, trials, rng).values())
nv = list(count_orders(naive_permute, 4, trials, rng).values())
x_fy, x_nv = chi_square_x100(dict(enumerate(fy)), trials), chi_square_x100(dict(enumerate(nv)), trials)
for c in pos:
    s.set(c, style="muted")
s.hide("fixed", "poss_t", *[f"poss{k}" for k in range(n + 1)])
BASE, MAXH, BW, BG = 520, 200, 18, 5
top = max(nv + fy)


def panel(key, x0, counts, title, style):
    for k, c in enumerate(counts):
        h = round(MAXH * c / top)
        s.box(f"{key}{k}", x0 + k * (BW + BG), BASE - h, "", w=BW, h=h, style=style)
    eh = round(MAXH * (trials / 24) / top)
    s.rect(f"{key}exp", x0 - 6, BASE - eh - 1, 24 * (BW + BG) - BG + 12, 2, style="red")
    s.label(f"{key}t", x0, 266, title, size=15, weight=700)
    s.label(f"{key}x", x0, BASE + 24, "24 possible orders of 4 items  ·  dashed line = 5,000 expected", size=12,
            style="muted")


panel("f", 60, fy, f"RANDOMLY-PERMUTE: χ² = {fmt2(x_fy)}", "blue")
s.count(swaps=n, trials=f"{trials:,}")
s.step(f"Is the shuffle really fair? Shuffle 4 items <b>{trials:,} times</b> and count each of the 24 orders. "
       f"All bars sit near 5,000 (from {min(fy):,} to {max(fy):,}); χ² = <b>{fmt2(x_fy)}</b> is below the 5% "
       f"critical value {fmt2(CHI2_CRIT_X100)}.", phase="Test", title="Chi-square test of uniformity", dur=4.2)
panel("n", 673, nv, f"Naive RANDOM(1, n): χ² = {fmt2(x_nv)}", "red")
s.step(f"The tempting bug, swapping with <b>RANDOM(1, n)</b>, gives 4⁴ = 256 equally likely runs over 24 orders, "
       f"which cannot divide evenly: counts from {min(nv):,} to {max(nv):,}. Clearly <b>biased</b>.",
       phase="Test", title="The naive shuffle is biased", dur=4.4, still=True)
for c in pos:
    s.set(c, style="done")
s.step(f"Done. Audit order <b>{' → '.join(pos)}</b>, produced in Θ(n) time with n random numbers. "
       "Picking from the <b>unplaced items only</b> is what makes every order equally likely.",
       phase="Done", title="Fair order, verified", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
