"""Animation trace for Bellman-Ford, driven by the real implementation's hook."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from bellman_ford import INF, bellman_ford, find_negative_cycle, fmt, load  # noqa: E402

m = load(HERE.parent / "data" / "fx_quotes.csv")
N, E = m.names, m.edges
n = len(N)
POS = {"MYR": (640, 320), "USD": (300, 170), "SGD": (300, 450), "EUR": (720, 150), "GBP": (960, 250),
       "JPY": (900, 470)}
# where each node's "d" and amount labels go, chosen to stay clear of its edges: (dx, dy, anchor)
LAB = {"MYR": (0, 50, "middle"), "USD": (-42, -4, "end"), "SGD": (-42, -4, "end"), "EUR": (0, -62, "middle"),
       "GBP": (0, 50, "middle"), "JPY": (0, 50, "middle")}
FULL = {"MYR": "Malaysian ringgit", "USD": "US dollar", "SGD": "Singapore dollar", "EUR": "Euro",
        "GBP": "Pound sterling", "JPY": "Japanese yen"}
BEND = {("MYR", "USD"): 28, ("USD", "MYR"): 28, ("MYR", "SGD"): 28, ("SGD", "MYR"): 28}


def eid(k):
    return f"e{k}"


def amount(v, d):
    return "" if d[v] == INF else f"≈ {math.exp(-d[v] / 1e6):.4f} {N[v]}"


def term(w):
    return f"({fmt(w)})" if w < 0 else fmt(w)


def show_d(d):
    for v in range(n):
        s.set(f"d{v}", text="d ∞" if d[v] == INF else f"d {fmt(d[v])}")
        s.set(f"amt{v}", text=amount(v, d))


def color_edges(pi, active=None, style="active"):
    tree = {(pi[v], v) for v in range(n) if pi[v] is not None}
    for k, (u, v, _) in enumerate(E):
        s.set(eid(k), style="done" if (u, v) in tree else "default")
    if active is not None:
        s.set(eid(active), style=style)


s = Scene("Bellman-Ford")
for name in N:
    s.node(name, *POS[name], name, r=30)
for k, (u, v, w) in enumerate(E):
    s.edge(eid(k), N[u], N[v], label=f"×{m.rates[k]}", directed=True, bend=BEND.get((N[u], N[v]), 0))
for v in range(n):
    x, y = POS[N[v]]
    dx, dy, anc = LAB[N[v]]
    s.label(f"d{v}", x + dx, y + dy, "", size=14, weight=700, anchor=anc)
    s.label(f"amt{v}", x + dx, y + dy + 17, "", size=12, style="muted", anchor=anc)
s.label("lg", 1040, 112, "Quotes (illustrative)", size=14, weight=700)
for k, (u, v, _) in enumerate(E):
    s.label(f"lg{k}", 1040, 138 + k * 21, f"{N[u]}→{N[v]}  {m.rates[k]}", size=13, style="muted")
s.step("A treasury desk in Kuala Lumpur sees 11 live FX quotes between 6 currencies. "
       "Is there a loop of trades that turns <b>1 ringgit into more than 1 ringgit</b>?",
       phase="Problem", title="Hunt for a currency-arbitrage loop", dur=3.6, still=True)

for k, (u, v, w) in enumerate(E):
    s.set(eid(k), label=fmt(w))
s.label("wnote", 1040, 392, "edge weight w = −ln(rate)", size=13, weight=700)
s.label("anote", 1040, 414, "≈ x: what 1 MYR buys", size=13, style="muted")
s.step("Take w = <b>−ln(rate)</b> on every edge. Multiplying rates becomes adding weights, so a loop with "
       "product &gt; 1 is a loop with total weight &lt; 0: a <b>negative cycle</b>.",
       phase="Transform", title="Turn products into sums", dur=3.4)

st = {"relaxed": 0, "pass_changes": []}


def hook(event, info, d, pi):
    if event == "init":
        show_d(d)
        s.set("MYR", style="blue")
        s.count(**{"pass": 0}, relaxed=0)
        s.step("INITIALIZE-SINGLE-SOURCE: start from MYR with d = 0; every other currency has d = ∞ "
               "(no conversion found yet).", phase="Initialise", title="Bellman-Ford from MYR", dur=2.6)
        s.set("MYR", style="default")
    elif event == "relax":
        p, k, improved = info
        u, v, w = E[k]
        if improved:
            st["relaxed"] += 1
            st["pass_changes"].append(k)
        s.count(**{"pass": p}, relaxed=st["relaxed"])
        if p != 1:
            return
        show_d(d)
        color_edges(pi, k, "active")
        s.set(N[v], style="active" if improved else "default")
        if improved:
            msg = (f"RELAX {N[u]}→<b>{N[v]}</b>: {fmt(d[u])} + {term(w)} = <b>{fmt(d[v])}</b> beats the old value, "
                   f"so set d({N[v]}) and {N[v]}.π = {N[u]}.")
        elif d[u] == INF:
            msg = f"RELAX {N[u]}→{N[v]}: d({N[u]}) is still ∞, so nothing changes yet."
        else:
            msg = (f"RELAX {N[u]}→{N[v]}: {fmt(d[u])} + {term(w)} = {fmt(d[u] + w)} is no better than "
                   f"d({N[v]}) = {fmt(d[v])}. Keep it.")
        s.step(msg, phase="Pass 1", title="Pass 1: relax all 11 edges in file order", dur=1.6 if improved else 1.25,
               still=(N[u], N[v]) == ("USD", "SGD"))
        s.set(N[v], style="default")
    elif event == "pass":
        p = info
        ch = st["pass_changes"]
        st["pass_changes"] = []
        show_d(d)
        color_edges(pi)
        for k in ch:
            s.set(eid(k), style="blue")
        if p == 1:
            s.step("Pass 1 done: every currency has a conversion path from MYR, drawn as green π edges. "
                   "Bellman-Ford now repeats the pass, |V| − 1 = 5 times in all.", phase="Pass 1", dur=2.8)
        elif p == 2:
            s.set("MYR", style="red")
            s.step(f"Pass 2: only SGD→MYR relaxes, and <b>d(MYR) falls to {fmt(d[0])}</b>: going round and back "
                   f"home gives 1 MYR ≈ {math.exp(-d[0] / 1e6):.4f} MYR. A shortest distance to the source itself can never be negative unless a negative cycle exists.",
                   phase="Pass 2", title="Pass 2: the source improves on itself", dur=3.6, still=True)
        else:
            names = ", ".join(f"{N[E[k][0]]}→{N[E[k][1]]}" for k in ch)
            s.step(f"Pass {p}: {len(ch)} edge{'s' if len(ch) != 1 else ''} relax ({names}). The values keep "
                   f"drifting down by 0.0025 each lap: a real shortest path would have settled.",
                   phase=f"Pass {p}", title=f"Pass {p} of 5", dur=2.0)
        for v in range(n):
            s.set(N[v], style="default")
    elif event == "check":
        k = info
        u, v, w = E[k]
        color_edges(pi, k, "red")
        s.set(N[v], style="red")
        s.step(f"Final check: edge {N[u]}→{N[v]} can still relax ({fmt(d[u])} + {term(w)} &lt; {fmt(d[v])}). "
               f"After |V| − 1 passes that is only possible with a negative cycle: <b>return FALSE</b>.",
               phase="Check", title="Check pass: can any edge still relax?", dur=3.2)


ok, d, pi = bellman_ford(n, E, N.index("MYR"), on_step=hook)
cyc = find_negative_cycle(n, E, d, pi)
on_loop = set(zip(cyc, cyc[1:] + cyc[:1]))
for k, (u, v, _) in enumerate(E):
    s.set(eid(k), style="red" if (u, v) in on_loop else "muted")
    if (u, v) in on_loop:
        s.set(eid(k), label=f"×{m.rates[k]}")
for v in range(n):
    s.set(N[v], style="red" if v in cyc else "muted")
    s.set(f"amt{v}", text="")
    s.set(f"d{v}", text="")
loop = " → ".join(N[v] for v in cyc + cyc[:1])
s.step(f"Walking back along π finds the loop <b>{loop}</b>: 0.2240 × 1.3400 × 3.3400 = <b>1.0025</b>, "
       f"a 0.253% gain per lap. Cost: 5 passes × 11 edges, Θ(VE).",
       phase="Done", title="Arbitrage loop found", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
