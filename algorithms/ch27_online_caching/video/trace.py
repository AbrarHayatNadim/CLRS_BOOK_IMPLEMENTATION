"""Animation trace for online caching, driven by the hooks of the real implementations: the request trace with a
hit/miss row per policy, and the 3 cache slots of the offline optimum (next request), LRU (last request) and
RANDOMIZED-MARKING (mark bits, seeded)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from online_caching import furthest_in_future, harmonic, k_phases, load, lru, randomized_marking  # noqa: E402

d = load(HERE.parent / "data" / "cdn_requests.json")
req, k, seed, trials = d["requests"], d["cache_size"], d["seed"], d["trials"]
n = len(req)
RW, RY = 66, 92
PANEL = {"o": 25, "l": 445, "m": 865}
NAMES = {"o": "Optimum (furthest in future)", "l": "LRU", "m": "RANDOMIZED-MARKING"}
ROWY = {"o": RY + 52, "l": RY + 76, "m": RY + 100}
SW, SY = 110, 300

ev = {"o": [], "l": [], "m": []}
fo = furthest_in_future(req, k, on_step=lambda *a: ev["o"].append(a))
fl = lru(req, k, on_step=lambda *a: ev["l"].append(a))
fm = randomized_marking(req, k, seed, on_step=lambda *a: ev["m"].append(a))


def rx(i):
    return row_x(n, i, RW, gap=5, x0=72)


def sx(p, j):
    return PANEL[p] + 22 + j * (SW + 12)


s = Scene("Online caching")
for i, b in enumerate(req):
    s.box(f"r{i}", rx(i), RY, b, sub=f"#{i + 1}", w=RW, h=46)
for p, lab in (("o", "OPT"), ("l", "LRU"), ("m", "MARK")):
    s.label(f"row{p}", 14, ROWY[p] + 16, lab, size=12, weight=800, style="muted")
for p, x0 in PANEL.items():
    s.rect(f"pan{p}", x0, 236, 390, 250, style="blue" if p == "m" else "muted", label=NAMES[p])
    for j in range(k):
        s.box(f"{p}s{j}", sx(p, j), SY, "empty", w=SW, h=70, style="muted")
    s.label(f"{p}o", x0 + 195, 420, "", size=17, anchor="middle", weight=800)
    s.label(f"{p}x", x0 + 195, 452, "", size=14, anchor="middle", weight=600, style="muted")
s.count(opt=0, lru=0, marking=0)
s.step(f"A CDN edge node keeps <b>{k} pages</b> of a bank's mobile web app; any other page means a slow fetch from the "
       "origin. Requests arrive one by one, and here users keep cycling through 4 pages.",
       phase="Problem", title="Which pages should a CDN edge cache keep?", dur=4.6, still=True)

miss = {"o": 0, "l": 0, "m": 0}
phase = {"m": 1}


def next_req(b, i):
    for t in range(i + 1, n):
        if req[t] == b:
            return f"next #{t + 1}"
    return "never again"


def apply(p, i):
    _, event, j, victim, slots, extra = ev[p][i]
    for jj in range(k):
        b = slots[jj]
        if b is None:
            s.set(f"{p}s{jj}", text="empty", sub=None, style="muted")
            continue
        if p == "o":
            sub = next_req(b, i)
        elif p == "l":
            sub = f"last #{extra[b] + 1}"
        else:
            sub = "marked" if extra[jj] else "unmarked"
        st = "default"
        if p == "m" and not extra[jj]:
            st = "muted"
        s.set(f"{p}s{jj}", text=b, sub=sub, style=st)
    s.set(f"{p}s{j}", style="done" if event == "hit" else "chosen")
    if event != "hit":
        miss[p] += 1
    s.box(f"{p}m{i}", rx(i), ROWY[p], "hit" if event == "hit" else "miss", w=RW, h=20,
          style="done" if event == "hit" else "red")
    if event == "hit":
        s.set(f"{p}o", text="HIT", style="done")
    elif victim:
        s.set(f"{p}o", text=f"MISS: evict {victim}", style="red")
    else:
        s.set(f"{p}o", text="MISS: fill empty slot", style="red")
    return event, victim


stills = {6, 12}
for i, b in enumerate(req):
    for t in range(n):
        s.set(f"r{t}", style="active" if t == i else ("muted" if t < i else "default"))
    eo, vo = apply("o", i)
    el, vl = apply("l", i)
    em, vm = apply("m", i)
    if em == "evict-new-phase":
        phase["m"] += 1
    s.set("mx", text=f"phase {phase['m']}  ·  seed {seed}")
    s.set("lx", text="evicts the least recently used")
    s.set("ox", text="knows the whole trace")
    s.count(opt=miss["o"], lru=miss["l"], marking=miss["m"])
    if em == "evict-new-phase":
        cap = (f"#{i + 1} <b>{b}</b>: all 3 cached pages are marked, so MARKING starts <b>phase {phase['m']}</b>: unmark all, "
               f"then evict a random one ({vm}).")
    elif em == "evict":
        cap = f"#{i + 1} <b>{b}</b>: MARKING evicts a random <i>unmarked</i> page ({vm}); marked pages are protected."
    elif em == "fill":
        cap = f"#{i + 1} <b>{b}</b>: the cache still has room, so every policy just loads it (a compulsory miss)."
    else:
        cap = f"#{i + 1} <b>{b}</b>: a hit for MARKING; it marks {b} as used in this phase."
    if el == "evict" and i >= 3:
        nr = next((t for t in range(i + 1, n) if req[t] == vl), None)
        if nr == i + 1:
            cap += f" LRU evicts {vl}, the very next request."
        elif nr is not None:
            cap += f" LRU evicts {vl}, needed again at #{nr + 1}."
        else:
            cap += f" LRU evicts {vl}."
    if eo == "hit" and el != "hit":
        cap += " The optimum kept it: a hit."
    s.step(cap, phase=f"Request #{i + 1}", title=f"Request #{i + 1}: {b}",
           dur=3.4 if i in stills else (2.6 if i < 6 else 1.9), still=(i in stills))

# results
s.hide(*[f"pan{p}" for p in PANEL], *[f"{p}s{j}" for p in PANEL for j in range(k)],
       *[f"{p}{c}" for p in PANEL for c in "ox"])
for t in range(n):
    s.set(f"r{t}", style="default")
total = sum(randomized_marking(req, k, sd).misses for sd in range(1, trials + 1))
mean = total / trials
opt = fo.misses
cards = [("Optimum", f"{opt}", "offline, hindsight", "done"),
         ("LRU", f"{fl.misses}", f"ratio {fl.misses / opt:.2f}  (guarantee {k})", "red"),
         (f"MARKING, seed {seed}", f"{fm.misses}", f"ratio {fm.misses / opt:.2f}", "blue"),
         (f"MARKING, {trials:,} seeds", f"{mean:.2f}", f"ratio {mean / opt:.2f}  (guarantee {float(2 * harmonic(k)):.2f})",
          "chosen")]
s.label("rh", 640, 270, f"Misses on {n} requests ({k_phases(req, k)} phases of ≤ {k} distinct pages)", size=19,
        anchor="middle", weight=800)
for j, (name, val, sub, stl) in enumerate(cards):
    x = row_x(4, j, 280, gap=18)
    s.label(f"cl{j}", x + 140, 318, name, size=16, anchor="middle", weight=800)
    s.box(f"cv{j}", x, 334, val, sub=sub, w=280, h=100, style=stl)
s.step(f"LRU misses <b>every</b> request: cycling through 4 pages with room for 3 defeats it. Random eviction "
       f"averages <b>{mean:.2f}</b> misses, ratio {mean / opt:.2f} to the optimum's {opt}: the adversary cannot predict it.",
       phase="Done", title="Misses: LRU vs randomized marking vs optimum", dur=5.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
