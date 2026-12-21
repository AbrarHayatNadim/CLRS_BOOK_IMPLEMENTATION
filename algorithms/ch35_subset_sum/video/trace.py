"""Animation trace for APPROX-SUBSET-SUM (with TRIM), driven by the real implementation's hook.
Row L: the list L_{i-1}; row L + x: the shifted copy; row merged: MERGE-LISTS, then TRIM and the cut at t."""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, fit_width, row_x  # noqa: E402
from subset_sum import approx_subset_sum, brute_force, exact_subset_sum, load  # noqa: E402

D = HERE.parent / "data"
c = load(D / "open_invoices.csv", D / "deposit.csv")
S, t, eps = c.amounts, c.deposit, c.eps
n = len(S)
delta = eps / (2 * n)
IW, IY = 140, 96
RA, RB, RC = 176, 290, 404          # row rectangles (top y)
BH, GAP = 58, 10

ex_sizes = []
ex = exact_subset_sum(S, t, lambda i, L, p, m, tr, k: ex_sizes.append(len(k)))


def bw(k):
    return min(104, fit_width(k, 104, GAP, 1150))


def place(ids, y):
    w = bw(len(ids))
    for k, e in enumerate(ids):
        s.set(e, x=row_x(len(ids), k, w, GAP), y=y + 26, w=w, h=BH)


s = Scene("Approximate subset sum")
for i in range(n):
    s.box(f"inv{i}", row_x(n, i, IW, 14), IY, f"RM {S[i]}", sub=c.ids[i], w=IW, h=62)
s.count(deposit=f"RM {t}")
s.step(f"A customer paid one lump sum of <b>RM {t}</b> with no remittance note. Accounts receivable must find which of "
       f"the {n} open invoices it settles: the subset with the <b>largest total not above RM {t}</b>.",
       phase="Problem", title="Which invoices does this deposit pay?", dur=4.4, still=True)
s.rect("rA", 40, RA, 1200, 100, style="muted", label="L (sums so far)")
s.rect("rB", 40, RB, 1200, 100, style="muted", label="L + next invoice")
s.rect("rC", 40, RC, 1200, 110, style="muted", label="merged, trimmed, cut at the deposit")
s.box("s0", 0, 0, "0", style="done")
place(["s0"], RA)
s.count(deposit=f"RM {t}", delta=f"{float(delta):.4f}")
s.step(f"Subset sum is NP-complete, and listing every subset total doubles the list with each invoice. "
       f"APPROX-SUBSET-SUM starts from L = ⟨0⟩ and <b>trims</b> sums within δ = ε/2n = {eps}/{2 * n} ≈ {float(delta) * 100:.1f}% "
       f"of a kept one.", phase="Plan", title=f"APPROX-SUBSET-SUM with ε = {eps}", dur=4.4)

cur = {0: "s0"}            # sum -> element id of the current list L (row A)
pending = []               # ids to drop at the next step


def hook(i, L, plus, merged, trimmed, kept):
    global cur
    x = S[i]
    s.remove(*pending)
    pending.clear()
    for j in range(n):
        s.set(f"inv{j}", style="active" if j == i else ("muted" if j < i else None))
    place([cur[y] for y, _ in L], RA)
    for e in cur.values():
        s.set(e, style=None)
    pids = []
    for y, _ in plus:
        pid = f"p{i}_{y}"
        s.box(pid, 0, 0, str(y), style="blue")
        pids.append(pid)
    place(pids, RB)
    s.count(deposit=f"RM {t}", delta=f"{float(delta):.4f}", list=len(L))
    s.step(f"Invoice {i + 1}, <b>{c.ids[i]}</b> (RM {x}): every sum in L either skips it or includes it, so add RM {x} "
           f"to each sum in L (blue).", phase=f"Invoice {i + 1} of {n}", title=f"Add {c.ids[i]}: L + {x}",
           dur=2.0 if i < 3 else 1.5)
    # MERGE-LISTS: entries containing invoice i come from the shifted copy
    order, plus_ids = [], {y: f"p{i}_{y}" for y, _ in plus}
    for y, idx in merged:
        order.append(cur[y] if i not in idx else plus_ids[y])
    used = set(order)
    dup = [pid for pid in pids if pid not in used]
    s.remove(*dup)
    place(order, RC)
    for e in order:
        s.set(e, style=None)
    s.count(deposit=f"RM {t}", delta=f"{float(delta):.4f}", list=len(merged))
    s.step(f"MERGE-LISTS gives one sorted list of <b>{len(merged)}</b> sums" +
           (f" ({len(dup)} duplicate dropped)." if dup else ".") +
           (" Nothing to trim yet: no two sums are this close." if len(merged) == len(trimmed) and all(y <= t for y, _ in trimmed) else ""),
           dur=2.0 if i < 3 else 1.5)
    keep_set = {y for y, _ in kept}
    tr_set = {y for y, _ in trimmed}
    gone = [(k, y) for k, (y, _) in enumerate(merged) if y not in tr_set]
    over = [(k, y) for k, (y, _) in enumerate(merged) if y in tr_set and y > t]
    if gone or over:
        for k, y in gone:
            s.set(order[k], style="muted")
        for k, y in over:
            s.set(order[k], style="red")
        for k, (y, _) in enumerate(merged):
            if y in keep_set:
                s.set(order[k], style="done")
        parts = []
        if gone:
            k0, y0 = gone[0]
            rep = max(z for z in tr_set if z < y0)
            parts.append(f"TRIM drops <b>{', '.join(str(y) for _, y in gone)}</b>: each is within {float(delta) * 100:.1f}% "
                         f"above a kept sum (e.g. {y0} ≤ {rep} × (1 + δ))")
        if over:
            parts.append(f"<b>{', '.join(str(y) for _, y in over)}</b> exceed{'s' if len(over) == 1 else ''} the deposit")
        s.count(deposit=f"RM {t}", delta=f"{float(delta):.4f}", list=len(kept), exact_list=ex_sizes[i])
        s.step("; ".join(parts) + f". L keeps <b>{len(kept)}</b> sums; the exact list would hold {ex_sizes[i]}.",
               phase=f"Invoice {i + 1} of {n}", title="TRIM, then remove sums above the deposit",
               dur=3.6 if i in (1, 4) else 2.6, still=(i == 4))
    for k, (y, _) in enumerate(merged):
        if y not in keep_set:
            pending.append(order[k])
    cur = {y: order[k] for k, (y, _) in enumerate(merged) if y in keep_set}


z, idx = approx_subset_sum(S, t, eps, on_step=hook)
s.remove(*pending)
place([cur[y] for y in sorted(cur)], RA)
for y, e in cur.items():
    s.set(e, style="done" if y == z else "muted")
s.remove("rB", "rC")
for j in range(n):
    s.set(f"inv{j}", style="blue" if j in idx else "muted")
s.counters.clear()
s.count(deposit=f"RM {t}", approx=f"RM {z}", list=len(cur))
s.step(f"The largest sum left is <b>RM {z}</b> = {' + '.join(c.ids[j] for j in idx)} (blue), RM {t - z} short of the "
       f"deposit. The guarantee: RM {z} ≥ best match ÷ (1 + ε), whatever the invoices.",
       phase="Approximate answer", title=f"APPROX-SUBSET-SUM: RM {z}", dur=4.2, still=True)

for y, e in cur.items():
    s.remove(e)
s.remove("rA")
s.label("le", 70, 268, "exact |L|", size=15, weight=700)
s.label("la", 70, 368, "trimmed |L|", size=15, weight=700)
ap_sizes = []
approx_subset_sum(S, t, eps, lambda i, L, p, m, tr, k: ap_sizes.append(len(k)))
for i in range(n):
    s.box(f"ex{i}", row_x(n, i, 120, 20, 260), 236, str(ex_sizes[i]), sub=f"after {c.ids[i]}", w=120, h=56, style="red")
    s.box(f"ap{i}", row_x(n, i, 120, 20, 260), 336, str(ap_sizes[i]), sub=f"after {c.ids[i]}", w=120, h=56, style="done")
for j in range(n):
    s.set(f"inv{j}", style="done" if j in ex[1] else "muted")
opt = brute_force(S, t)
s.counters.clear()
s.count(deposit=f"RM {t}", approx=f"RM {z}", exact=f"RM {ex[0]}")
s.step(f"EXACT-SUBSET-SUM keeps every sum and finds the perfect match <b>RM {ex[0]}</b> = {' + '.join(c.ids[j] for j in ex[1])} "
       f"(green), confirmed by brute force (RM {opt}). But its list grew to <b>{ex_sizes[-1]}</b> sums vs {max(ap_sizes)} trimmed.",
       phase="Exact check", title="Exact lists grow exponentially", dur=4.6)

s.counters.clear()
s.count(approx=f"RM {z}", exact=f"RM {ex[0]}", ratio=f"{ex[0] / z:.4f}")
s.step(f"Approximation: RM {z} vs optimum RM {ex[0]}, ratio <b>{ex[0] / z:.4f} ≤ 1 + ε = {float(1 + eps):.1f}</b>, never above "
       f"the deposit. Trimmed lists stay polynomial, so the time is <b>polynomial in n and 1/ε</b>: an FPTAS.",
       phase="Done", title=f"Within {(ex[0] / z - 1) * 100:.1f}% of the perfect match", dur=4.8, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
