"""Animation trace for difference constraints, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from difference_constraints import INF, clock, constraint_graph, load, solve  # noqa: E402

b = load(HERE.parent / "data" / "batch_constraints.csv")
J = b.jobs
nv = len(J) - 1
_, E = constraint_graph(nv, b.cons)
POS = {"v0": (660, 110), "I": (290, 250), "B": (790, 250), "L": (540, 360), "R": (290, 470), "G": (790, 470)}
FULL = {"L": "Close ledger", "I": "Interest accrual", "R": "Reconciliation", "G": "Regulatory report", "B": "Backup"}
# (dx, dy, anchor) of each job's d label, on the side free of edges
D_AT = {"I": (0, -42, "middle"), "B": (0, -42, "middle"), "L": (0, -44, "middle"), "R": (0, 54, "middle"),
        "G": (0, 54, "middle"), "v0": (-40, 5, "end")}
PX = 1000                                          # constraint panel x


def eid(k):
    return f"e{k}"


def dtxt(x):
    return "d ∞" if x == INF else f"d {x}"


def rule_txt(k):
    j, i, c = b.cons[k]
    return f"{J[j]} − {J[i]} ≤ {c}"


s = Scene("Difference constraints")
for v in range(1, nv + 1):
    s.node(J[v], *POS[J[v]], J[v], r=30)
    s.label("nm" + J[v], POS[J[v]][0], POS[J[v]][1] + (-60 if D_AT[J[v]][1] < 0 else 72), FULL[J[v]], size=12,
            style="muted", anchor="middle")
s.label("ph", PX, 112, "Rules (minutes, x = start time)", size=14, weight=700)
for k in range(len(b.cons)):
    s.label(f"r{k}", PX, 140 + k * 24, rule_txt(k), size=14, style="muted")
s.label("ex1", PX, 352, "x − y ≤ −30: x starts at least", size=12, style="muted")
s.label("ex2", PX, 368, "30 min before y", size=12, style="muted")
s.step("A bank's overnight batch has 5 jobs with timing rules, e.g. <i>interest accrual starts at least 30 min after "
       "ledger close</i>, <i>the report starts within 120 min of it</i>. Is there a start time for every job that obeys "
       "all 8?", phase="Problem", title="Schedule the overnight batch", dur=4.0, still=True)

s.node("v0", *POS["v0"], "v0", r=26, style="blue")
for k, (u, v, w) in enumerate(E):
    s.edge(eid(k), J[u], J[v], label=None if u == 0 else str(w), directed=True, style="muted" if u == 0 else None)
for name in J:
    dx, dy, anc = D_AT[name]
    s.label("d" + name, POS[name][0] + dx, POS[name][1] + dy, "", size=14, weight=700, anchor=anc)
s.label("v0note", POS["v0"][0] + 40, POS["v0"][1] + 5, "0-weight edge to every job", size=12, style="muted")
s.step("Each rule x_j − x_i ≤ b becomes an edge i → j of weight b. An extra vertex <b>v0</b> gets a "
       "0-weight edge to every job. CLRS Theorem 22.9: no negative cycle ⇒ x = shortest distances from v0 is a schedule.",
       phase="Build", title="The constraint graph", dur=4.2, still=True)

st = {"relaxed": 0, "changes": []}


def show(d, pi, active=None, style="active"):
    for v, name in enumerate(J):
        s.set("d" + name, text=dtxt(d[v]))
    tree = {(pi[v], v) for v in range(len(J)) if pi[v] is not None}
    for k, (u, v, _) in enumerate(E):
        if u == 0:
            continue
        s.set(eid(k), style="done" if (u, v) in tree else "default")
        s.set(f"r{k - nv}", style="muted")
    if active is not None:
        s.set(eid(active), style=style)
        if E[active][0] != 0:
            s.set(f"r{active - nv}", style=style)


def hook(event, info, d, pi):
    if event == "init":
        show(d, pi)
        s.count(**{"pass": 0}, relaxed=0)
        s.step("INITIALIZE-SINGLE-SOURCE from v0: d(v0) = 0, every job d = ∞.", phase="Initialise",
               title="Bellman-Ford from v0", dur=2.4)
    elif event == "relax":
        p, k, improved = info
        u, v, w = E[k]
        if improved:
            st["relaxed"] += 1
            st["changes"].append(k)
        s.count(**{"pass": p}, relaxed=st["relaxed"])
        if p != 1 or (u == 0 and k != nv - 1):
            return
        if u == 0:                                  # the five v0 edges, shown as one step
            show(d, pi)
            for kk in range(nv):
                s.set(eid(kk), style="blue")
            s.step("Pass 1 starts with the five v0 edges: every job gets d = 0. So d is never positive: "
                   "think of d as <b>minutes relative to the last job</b>.", phase="Pass 1",
                   title="Pass 1: relax all 13 edges in order", dur=3.0)
            for kk in range(nv):
                s.hide(eid(kk))
            s.set("v0note", text="0-weight edges to every job (hidden)")
            return
        show(d, pi, k, "active")
        s.set(J[v], style="active" if improved else "default")
        j, i, c = b.cons[k - nv]
        if improved:
            msg = (f"Rule <i>{rule_txt(k - nv)}</i>: RELAX {J[u]}→{J[v]} gives d({J[v]}) = {d[u]} + ({w}) = "
                   f"<b>{d[v]}</b>. {J[v]} must move earlier to respect the rule.")
        else:
            msg = (f"Rule <i>{rule_txt(k - nv)}</i>: {d[u]} + {w} = {d[u] + w} ≥ d({J[v]}) = {d[v]}, "
                   f"already satisfied. No change.")
        s.step(msg, phase="Pass 1", dur=2.2 if improved else 1.8, still=(J[u], J[v]) == ("G", "R"))
        s.set(J[v], style="default")
    elif event == "pass":
        p = info
        ch, st["changes"] = st["changes"], []
        if p == 1:
            show(d, pi)
            s.step("Pass 1 done. Green edges are the π tree. But moving some jobs earlier may break rules already "
                   "checked, so Bellman-Ford sweeps again (|V| − 1 = 5 passes).", phase="Pass 1", dur=3.0)
            return
        show(d, pi)
        for k in ch:
            s.set(eid(k), style="blue")
            s.set(f"r{k - nv}", style="blue")
        if ch:
            names = ", ".join(f"{J[E[k][0]]}→{J[E[k][1]]}" for k in ch)
            s.step(f"Pass {p}: {len(ch)} relaxation{'s' if len(ch) > 1 else ''} ({names}). The earlier changes ripple "
                   f"along chains of rules: now d = {', '.join(f'{J[v]} {d[v]}' for v in range(1, nv + 1))}.",
                   phase=f"Pass {p}", title=f"Pass {p}: changes ripple along the rules", dur=3.0,
                   still=(p == 3))
        elif p == nv:
            s.step("Passes 4 and 5 change nothing: every rule holds. (An implementation could stop early here.)",
                   phase="Passes 4-5", title="Passes 4 and 5: nothing changes", dur=2.4)
    elif event == "check":
        show(d, pi)
        s.step("Check pass: no edge can still relax, so there is <b>no negative cycle</b>. The rules are consistent, "
               "and x = d is a valid schedule.", phase="Check", title="Check: feasible", dur=2.6)


ok, x, _ = solve(nv, b.cons, on_step=hook)
shift = -min(x[1:])
TY, X0, PXM = 360, 150, 8                         # timeline: y, x of 22:00, pixels per minute
for k in range(len(E)):
    s.remove(eid(k))
s.remove("v0", "dv0", "v0note")
s.rect("axis", X0, TY - 2, PXM * 100, 4, style="muted")
for t in range(0, 101, 30):
    s.label(f"tick{t}", X0 + PXM * t, TY + 110, clock(22 * 60, t), size=13, style="muted", anchor="middle")
for v in range(1, nv + 1):
    nx = X0 + PXM * (x[v] + shift)
    up = J[v] in ("L", "B", "G")                   # alternate labels above/below to avoid overlaps
    s.set(J[v], x=nx, y=TY, style="done")
    s.set("d" + J[v], x=nx, y=TY + (-44 if up else 56), text=f"{clock(22 * 60, x[v] + shift)}")
    s.set("nm" + J[v], x=nx, y=TY + (-62 if up else 74))
s.step(f"Shift every x by +{shift} (adding a constant keeps all differences) and start at 22:00: "
       f"<b>{', '.join(f'{J[v]} {clock(22 * 60, x[v] + shift)}' for v in sorted(range(1, nv + 1), key=lambda v: x[v]))}</b>. "
       f"All 8 rules hold.", phase="Done", title="A feasible batch schedule", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
