"""Animation trace for transitive closure, driven by the real implementation's hook.
Left: the approval hierarchy. Right: the 0/1 matrix T as a grid of boxes."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from transitive_closure import load, mutual_pairs, transitive_closure  # noqa: E402

g = load(HERE.parent / "data" / "approval_rights.csv")
N = g.names
n = len(N)
POS = {"CFO": (300, 130), "FC": (300, 240), "APM": (180, 350), "ARM": (420, 350), "APC": (180, 470), "ARC": (420, 470)}
FULL = {"CFO": "Chief Financial Officer", "FC": "Financial Controller", "APM": "Payables Manager",
        "ARM": "Receivables Manager", "APC": "Payables Clerk", "ARC": "Receivables Clerk"}
CW, CH, GAP = 72, 54, 6
GX, GY = 740, 150

events = []
T, added = transitive_closure(n, g.edges, on_step=lambda ev, info: events.append((ev, dict(info, T=[r[:] for r in info["T"]]))))


def cx(j):
    return GX + j * (CW + GAP)


def cy(i):
    return GY + i * (CH + GAP)


def eid(u, v):
    return f"e{u}_{v}"


s = Scene("Transitive closure")
pairs = set(g.edges)
for name in N:
    s.node(name, *POS[name], name, r=30)
for u, v in g.edges:
    s.edge(eid(u, v), N[u], N[v], directed=True, bend=22 if (v, u) in pairs else 0)
s.label("lgt", 560, 112, "Roles", size=14, weight=700)
for k, name in enumerate(N):
    s.label(f"lg{k}", 560, 138 + k * 24, f"{name}  {FULL[name]}", size=14, style="muted")
s.step("Finance roles and <b>direct approval rights</b>: an arrow X → Y means X may approve Y's payments and claims. "
       "Audit asks: <b>who can approve whom through any chain of delegation?</b>",
       phase="Problem", title="Who can approve whom?", dur=3.6, still=True)

s.hide(*[f"lg{k}" for k in range(n)], "lgt")
s.label("mt", GX - 60, GY - 46, "T(0): direct rights (and everyone 'reaches' themselves)", size=16, weight=700)
for j, name in enumerate(N):
    s.label(f"ch{j}", cx(j) + CW / 2, GY - 12, name, size=13, weight=700, anchor="middle", style="muted")
    s.label(f"rh{j}", GX - 12, cy(j) + CH / 2 + 5, name, size=13, weight=700, anchor="end", style="muted")
T0 = events[0][1]["T"]
for i in range(n):
    for j in range(n):
        s.box(f"m{i}_{j}", cx(j), cy(i), str(T0[i][j]), w=CW, h=CH, style=None if T0[i][j] else "muted")
s.label("note", GX - 60, 534, "row approves column:  1 = yes, 0 = no", size=15, style="blue")
s.count(round="–", rights=sum(T0[i][j] for i in range(n) for j in range(n) if i != j))
s.step("<b>T(0)</b> marks each direct right with 1, plus 1 on the diagonal. Rows are approvers, columns are the people "
       "whose requests they approve.", phase="Initialise", title="A 0/1 matrix of approval rights", dur=3.2)


def base():
    for i in range(n):
        for j in range(n):
            s.set(f"m{i}_{j}", style=None if s.el[f"m{i}_{j}"]["text"] == "1" else "muted")
    for u, v in g.edges:
        s.set(eid(u, v), style="default")
    for name in N:
        s.set(name, style="default")


def round_hl(k):
    base()
    for x in range(n):
        s.set(f"m{k}_{x}", style="blue")
        s.set(f"m{x}_{k}", style="blue")
    s.set(N[k], style="blue")


sets = {}
for ev, info in events:
    if ev == "set":
        sets.setdefault(info["k"], []).append(info)
rights = sum(T0[i][j] for i in range(n) for j in range(n) if i != j)

for k in range(n):
    K = N[k]
    lst = sets.get(k, [])
    s.set("mt", text=f"Round k = {K}: chains may pass through {K}")
    s.set("note", text=f"t[i][j] = t[i][j]  OR  ( t[i][{K}] AND t[{K}][j] )")
    if k == 0:
        round_hl(k)
        s.count(round=K, rights=rights)
        s.step(f"Round {K}: a new right i → j appears if i reaches <b>{K}</b> (column {K}) and {K} reaches j (row {K}). "
               f"Nobody approves the CFO, so column CFO has no other 1: <b>nothing changes</b>.",
               phase=f"k = {K}", title="Allow one more role in the middle of a chain", dur=3.4)
        continue
    if k >= 4:
        continue
    for idx, x in enumerate(lst):
        i, j = x["i"], x["j"]
        rights += 1
        if k == 1 and idx == 0:
            round_hl(k)
            s.set(f"m{i}_{k}", style="active")
            s.set(f"m{k}_{j}", style="active")
            for a, b in ((i, k), (k, j)):
                if (a, b) in pairs:
                    s.set(eid(a, b), style="active")
            s.set(N[i], style="active")
            s.set(N[j], style="active")
            s.set(f"m{i}_{j}", text="1", style="chosen")
            s.count(round=K, rights=rights)
            s.step(f"{N[i]} approves {K} (1) AND {K} approves {N[j]} (1), so <b>{N[i]} can approve {N[j]}</b> "
                   f"indirectly: the 0 becomes 1.", phase=f"k = {K}", dur=3.4, still=True)
        else:
            s.set(f"m{i}_{j}", text="1")
    round_hl(k)
    for x in lst:
        s.set(f"m{x['i']}_{x['j']}", style="chosen")
    s.count(round=K, rights=rights)
    rest = [x for x in lst if not (k == 1 and x is lst[0])]
    names_ch = ", ".join(f"{N[x['i']]} → {N[x['j']]}" for x in rest)
    msg = {1: f"Also {names_ch}: the CFO inherits everything the controller can approve.",
           2: f"Through the payables manager: {names_ch}. Note ARM → APC: the AR manager can sign off payables work.",
           3: f"Through the receivables manager: {names_ch}."}[k]
    s.step(f"Round <b>{K}</b>, {len(lst)} new {'right' if len(lst) == 1 else 'rights'}. " + msg, phase=f"k = {K}", dur=3.4)

base()
s.set("mt", text="Rounds APC and ARC")
s.set("note", text="Clerks approve nobody: rows APC and ARC hold only their own 1")
s.count(round="ARC", rights=rights)
s.step("Rounds APC and ARC add nothing: clerks approve nobody, so no chain can pass through them.",
       phase="k = APC, ARC", dur=2.6)

# --- reading answers off the closure -------------------------------------------------------------
base()
r = N.index("ARM")
for j in range(n):
    s.set(f"m{r}_{j}", style="blue" if T[r][j] else "muted")
can = [N[j] for j in range(n) if j != r and T[r][j]]
s.set("ARM", style="blue")
for j in range(n):
    if j != r and T[r][j]:
        s.set(N[j], style="chosen")
s.set("mt", text="Closure T: read a row")
s.set("note", text="Row ARM: everyone the receivables manager can approve")
s.step(f"Read a <b>row</b> to see what a role can approve: ARM can approve <b>{', '.join(can)}</b>. "
       f"ARM → APC is not on the chart; it comes through APM.", phase="Read", title="Reading the closure", dur=3.4)
base()
c = N.index("APC")
for i in range(n):
    s.set(f"m{i}_{c}", style="blue" if T[i][c] else "muted")
who = [N[i] for i in range(n) if i != c and T[i][c]]
s.set("APC", style="blue")
for i in range(n):
    if i != c and T[i][c]:
        s.set(N[i], style="chosen")
s.set("note", text="Column APC: everyone who can approve the payables clerk")
s.step(f"Read a <b>column</b> to see who can approve a role: the payables clerk's claims can be signed by "
       f"<b>{', '.join(who)}</b>, 4 people although the chart shows one.", dur=3.4)
base()

flags = mutual_pairs(T)
for i, j in flags:
    s.set(f"m{i}_{j}", style="red")
    s.set(f"m{j}_{i}", style="red")
    s.set(eid(i, j), style="red")
    s.set(eid(j, i), style="red")
    s.set(N[i], style="red")
    s.set(N[j], style="red")
s.set("mt", text="Closure T: every right, direct or indirect")
s.set("note", text="Red: T[i][j] = T[j][i] = 1, a mutual-approval pair")
fl = ", ".join(f"{N[a]} ↔ {N[b]}" for a, b in flags)
s.step(f"Audit check: <b>{fl}</b> can approve each other (each covers the other's leave). A manager could route a claim "
       f"to the other and get it back approved: a <b>segregation-of-duties</b> red flag.",
       phase="Audit", title="Red flag: mutual approval", dur=3.6, still=True)

base()
for i in range(n):
    for j in range(n):
        if T[i][j]:
            s.set(f"m{i}_{j}", style="done")
direct = len(set(g.edges))
s.set("note", text=f"{direct} direct rights  →  {rights} rights after closure")
s.step(f"Done: {direct} direct rights grow to <b>{rights}</b>; {rights - direct} are indirect. "
       f"Θ(n³) time, like Floyd-Warshall, but with bits (OR, AND) instead of numbers (min, +).",
       phase="Done", title="Approval closure complete", dur=4.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
