"""Animation trace for MOVE-TO-FRONT on the saved-payee list, driven by the implementation's hook.
Three panels: MTF (online), the fixed initial list, and the exact offline optimum's schedule."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from move_to_front import best_static, inversions, load, move_to_front, offline_opt, static_cost  # noqa: E402

d = load(HERE.parent / "data" / "payees.json")
L0, req = d["initial_list"], d["requests"]
n, m = len(L0), len(req)
PX = {"m": 60, "s": 460, "o": 860}
BW, BH, Y0, GAP = 250, 50, 240, 10
s = Scene("Move-to-front")


def by(rank):
    return Y0 + rank * (BH + GAP)


for t, x in enumerate(req):
    s.box(f"q{t}", row_x(m, t, 88, gap=6), 100, x, w=88, h=40, style="default")
titles = {"m": "MOVE-TO-FRONT (online)", "s": "Fixed list (never reorder)", "o": "Offline optimum (knows the future)"}
for p, x0 in PX.items():
    s.rect(f"panel{p}", x0, 178, 360, 380, style="blue" if p == "m" else "muted", label=titles[p])
    for k in range(n):
        s.label(f"{p}n{k}", x0 + 36, by(k) + 32, str(k + 1), size=15, anchor="middle", weight=800, style="muted")
    for k, item in enumerate(L0):
        s.box(f"{p}_{item}", x0 + 70, by(k), item, w=BW, h=BH)
s.count(mtf=0, fixed=0, optimum=0)
s.step("A banking app lists 5 saved payees; reaching position i costs i, each adjacent swap costs 1. Next month's "
       "12 transfers (top) arrive one at a time. How should the list reorder itself?",
       phase="Problem", title="Order a banking app's saved payees", dur=4.6, still=True)

opt_total, lists = offline_opt(L0, req)
setup = inversions(L0, lists[0])
for k, item in enumerate(lists[0]):
    s.set(f"o_{item}", y=by(k))
cost = {"m": 0, "s": 0, "o": setup}
s.count(mtf=0, fixed=0, optimum=cost["o"])
s.step(f"The offline optimum sees all 12 transfers in advance, so it pays {setup} swaps up front to lift "
       "<b>TNB</b> and <b>Family</b> to the top. MTF only ever sees the past.", phase="Set-up",
       title="Three ways to serve the same transfers", dur=3.6)


def hook(t, x, rank, before, after):
    for u in range(m):
        s.set(f"q{u}", style="active" if u == t else ("muted" if u < t else "default"))
    # fixed list and optimum: pay the position of x
    rs = L0.index(x) + 1
    ro = lists[t].index(x) + 1
    swaps_o = inversions(lists[t], lists[t + 1])
    cost["s"] += rs
    cost["o"] += ro + swaps_o
    for p in "mso":
        for item in L0:
            s.set(f"{p}_{item}", style="default")
    s.set(f"m_{x}", style="active")
    s.set(f"s_{x}", style="active")
    s.set(f"o_{x}", style="active")
    if t < 2:
        s.pointer("pm", f"m_{x}", f"position {rank}", side="bottom")
        s.count(mtf=cost["m"] + rank, fixed=cost["s"], optimum=cost["o"] - swaps_o)
        s.step(f"Transfer {t + 1}: <b>{x}</b>. MTF scrolls to position {rank} (cost {rank}); the fixed list pays {rs}; "
               f"the optimum pays {ro}.", phase=f"Transfer {t + 1}", title="Serve each transfer as it arrives",
               dur=2.8, still=(t == 0))
        s.remove("pm")
    cost["m"] += 2 * rank - 1
    for k, item in enumerate(after):
        s.set(f"m_{item}", y=by(k))
    for k, item in enumerate(lists[t + 1]):
        s.set(f"o_{item}", y=by(k))
    s.set(f"m_{x}", style="chosen")
    s.count(mtf=cost["m"], fixed=cost["s"], optimum=cost["o"])
    if t < 2:
        cap = (f"MTF moves {x} to the front with {rank - 1} swaps: total {2 * rank - 1} for this transfer. "
               + ("Already on top, nothing to move." if rank == 1 else "The next Family transfer will cost 1."))
    elif rank == 1:
        cap = f"Transfer {t + 1}: <b>{x}</b> is already on top in MTF: cost 1, no swaps."
    else:
        cap = (f"Transfer {t + 1}: <b>{x}</b> at position {rank}: MTF pays {rank} + {rank - 1} swaps and moves it up. "
               f"Fixed list pays {rs}.")
        if swaps_o:
            cap += f" The optimum also reorders ({swaps_o} swap{'s' if swaps_o > 1 else ''})."
    s.step(cap, phase=f"Transfer {t + 1}", dur=2.6 if t < 2 else 2.2, still=(t == 7))


access, swaps, hist = move_to_front(L0, req, on_step=hook)
mtf = access + swaps
assert cost["m"] == mtf and cost["o"] == opt_total and cost["s"] == static_cost(L0, req)

bs, order = best_static(L0, req)
for u in range(m):
    s.set(f"q{u}", style="muted")
s.hide(*[f"{p}_{it}" for p in "mso" for it in L0], *[f"{p}n{k}" for p in "mso" for k in range(n)],
       *[f"panel{p}" for p in "mso"])
cards = [("MOVE-TO-FRONT", mtf, f"{access} scrolled + {swaps} swaps", "chosen"),
         ("fixed list", cost["s"], "never reorders", "red"),
         ("best fixed list", bs, "hindsight, incl. set-up", "blue"),
         ("offline optimum", opt_total, "knows every transfer", "done")]
for j, (name, c, sub, stl) in enumerate(cards):
    x = row_x(4, j, 260, gap=24)
    s.label(f"cn{j}", x + 130, 245, name, size=17, anchor="middle", weight=800)
    s.box(f"cv{j}", x, 262, str(c), sub=sub, w=260, h=100, style=stl)
s.label("ratio", 640, 450, f"MTF ÷ optimum = {mtf}/{opt_total} = {mtf / opt_total:.2f}   (CLRS guarantee: at most 4)",
        size=22, anchor="middle", weight=800)
s.label("ratio2", 640, 492, f"Final MTF list: {', '.join(hist[-1])}", size=17, anchor="middle", weight=600,
        style="muted")
s.step(f"MOVE-TO-FRONT paid <b>{mtf}</b>, far below the fixed list's {cost['s']} and only <b>{mtf / opt_total:.1f}×</b> "
       f"the optimum's {opt_total}, without seeing the future. The guarantee is 4× on any month.",
       phase="Done", title="One month of transfers: total cost", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
