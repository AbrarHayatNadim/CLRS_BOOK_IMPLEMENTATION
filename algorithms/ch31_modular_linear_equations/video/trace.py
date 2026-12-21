"""Animation trace for MODULAR-LINEAR-EQUATION-SOLVER, driven by the real implementation's hook.
Left: the four real-world congruences. Middle: the EXTENDED-EUCLID(a, n) table (one row per call).
Right: the solutions x0 + i(n/d) as they are printed."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from modular_linear_equations import load, modular_linear_equation_solver  # noqa: E402

cases = load(HERE.parent / "data" / "congruences.csv")
LX, LW, LH = 40, 250, 62
TX, CW, RH, HY = 320, 100, 48, 112
RX, RW = 990, 250
COLS = ["a", "b", "⌊a/b⌋", "gcd", "x", "y"]
SHORT = {"Fee audit A": "fee audit A", "Renewal month": "renewal month", "Fee audit B": "fee audit B", "Weekday": "weekday"}


def tx(c):
    return TX + c * (CW + 8)


def ty(r):
    return HY + 50 + r * (RH + 8)


def eq(c):
    return f"{c.a}x ≡ {c.b} (mod {c.n})"


s = Scene("Modular linear equations")
for i, c in enumerate(cases):
    s.box(f"c{i}", 60, 112 + i * 100, eq(c), sub=f"{c.name}: {c.question}", w=1160, h=80)
s.step("Four questions from the back office, each of the form <b>a·x ≡ b (mod n)</b>: two fee reconciliations "
       "where only the sen of a total survive, a renewal calendar and a weekday question.",
       phase="Problem", title="Reconciliation and calendar questions", dur=4.0, still=True)

for i, c in enumerate(cases):
    s.set(f"c{i}", x=LX, y=112 + i * 76, w=LW, h=LH, sub=c.name)
for k, name in enumerate(COLS):
    s.box(f"h{k}", tx(k), HY, name, w=CW, h=40, style="blue")
for r in range(4):
    for k in range(6):
        s.box(f"r{r}c{k}", tx(k), ty(r), "", w=CW, h=RH, style="muted")
        s.hide(f"r{r}c{k}")
s.label("sol_t", RX + RW / 2, HY + 26, "solutions x (mod n)", size=17, anchor="middle", weight=700, style="blue")
for k in range(4):
    s.box(f"x{k}", RX, HY + 50 + k * 68, "", w=RW, h=60, style="done")
    s.hide(f"x{k}")
s.label("l1", TX, 430, "", size=21, weight=700)
s.label("l2", TX, 470, "", size=21, weight=700)
s.label("l3", TX, 510, "", size=18, weight=500)
s.step("The solver runs EXTENDED-EUCLID(a, n) to get d = gcd(a, n) and x′ with a·x′ ≡ d. A solution exists "
       "<b>only if d divides b</b>, and then there are exactly <b>d</b> of them, n/d apart.",
       phase="Plan", title="MODULAR-LINEAR-EQUATION-SOLVER(a, b, n)", dur=3.6)

state = {"case": 0}
STORY = {
    0: lambda x: f"{x} transactions × 14 sen = RM {x * 14 / 100:.2f}",
    1: lambda x: f"renewal {x}: month {8 * x} ≡ 8 = Sep",
    3: lambda x: f"instalment {x}: day {30 * x} = Sat",
}


def show_table(sol, style="default"):
    for r in range(4):
        for k in range(6):
            s.hide(f"r{r}c{k}")
    for r, row in enumerate(sol.rows):
        a, b, qq, d, x, y = row
        for k, v in enumerate((a, b, qq if qq >= 0 else "—", d, x, y)):
            s.set(f"r{r}c{k}", text=str(v), style=style)
            s.show(f"r{r}c{k}")
    s.set("r0c3", style="chosen")
    s.set("r0c4", style="chosen")


def hook(event, sol):
    i, c = state["case"], cases[state["case"]]
    detail = i == 0
    if event == "euclid":
        for k in range(4):
            s.hide(f"x{k}")
        s.set("l1", text="", style="default")
        s.set("l2", text="")
        s.set("l3", text="")
        show_table(sol)
        if detail:
            s.step(f"EXTENDED-EUCLID({sol.a}, {sol.n}) gives (d, x′, y′) = <b>({sol.d}, {sol.x_prime}, {sol.rows[0][5]})</b>: "
                   f"{sol.a}·({sol.x_prime}) + {sol.n}·{sol.rows[0][5]} = {sol.d}.",
                   phase=c.name, title=f"{c.name}: {eq(c)}", dur=3.2)
    elif event == "check":
        ok = sol.b % sol.d == 0
        s.set("l1", text=f"d = {sol.d} {'divides' if ok else 'does not divide'} b = {sol.b}  {'✓' if ok else '✗'}",
              style="done" if ok else "red")
        if not ok:
            s.set(f"c{i}", style="red")
            s.set("l2", text=f"every {sol.a}·x mod {sol.n} is a multiple of {sol.d}: 0, {sol.d}, {2 * sol.d}, … never {sol.b}",
                  style="red")
            s.set("l3", text="→ the fee total cannot end in this way: flag the ledger for review")
            s.step(f"d = {sol.d} does not divide {sol.b}, so there are <b>no solutions</b>: a 12-sen fee can never leave "
                   f".50 in the sen column. The ledger entry is wrong and goes to review.",
                   phase=c.name, title=f"{c.name}: {eq(c)}", dur=3.8, still=True)
        elif detail:
            s.step(f"d = {sol.d} divides b = {sol.b}, so solutions exist, exactly <b>{sol.d}</b> of them modulo {sol.n}, "
                   f"spaced n/d = {sol.n // sol.d} apart.", dur=2.6)
    elif event == "x0":
        s.set("l2", text=f"x₀ = x′·(b/d) mod n = ({sol.x_prime})·{sol.b // sol.d} mod {sol.n} = {sol.x0}", style="blue")
        if detail:
            s.step(f"Scale the Bézout solution: x′ solves a·x ≡ d, so x₀ = x′·(b/d) solves a·x ≡ b. "
                   f"({sol.x_prime})·{sol.b // sol.d} mod {sol.n} = <b>{sol.x0}</b>.", dur=3.0)
    elif event == "solution":
        k = len(sol.xs) - 1
        x = sol.xs[-1]
        s.set(f"x{k}", text=f"x = {x}", sub=STORY[i](x))
        s.show(f"x{k}")
        if detail:
            s.set("l3", text=f"xᵢ = x₀ + i·(n/d) mod n = {sol.x0} + i·{sol.n // sol.d} mod {sol.n}")
            s.step(f"Solution i = {k}: ({sol.x0} + {k}·{sol.n // sol.d}) mod {sol.n} = <b>{x}</b>. Check: "
                   f"{sol.a}·{x} = {sol.a * x}, which ends in {sol.a * x % sol.n:02d}.", dur=3.0, still=(k == 1))


results = []
for i, c in enumerate(cases):
    state["case"] = i
    for j in range(len(cases)):
        if s.el[f"c{j}"].get("style") == "active":
            s.set(f"c{j}", style="done" if results[j].xs else "red")
    s.set(f"c{i}", style="active")
    sol = modular_linear_equation_solver(c.a, c.b, c.n, on_step=hook)
    results.append(sol)
    if i == 0:
        s.step(f"The sen column fits <b>45 or 95</b> transactions (mod 100): the terminal log of 145 transactions "
               f"is consistent, a log of 150 is not.", dur=3.2)
    elif i == 1:
        s.step(f"Same three steps: EXTENDED-EUCLID(8, 12) gives d = 4, which divides 8. Four solutions, 12/4 = 3 apart: "
               f"renewals <b>1, 4, 7, 10</b> (and every third one after) land in September.",
               phase=c.name, title=f"{c.name}: {eq(c)}", dur=4.0)
    elif i == 3:
        s.step(f"30 ≡ 2 (mod 7) and gcd(2, 7) = 1: exactly <b>one</b> solution, x = 6. Instalment 6 is due on day 180, "
               f"a Saturday, and then every 7th instalment.", phase=c.name, title=f"{c.name}: {eq(c)}", dur=4.0)

for j in range(len(cases)):
    s.set(f"c{j}", style="done" if results[j].xs else "red")
for r in range(4):
    for k in range(6):
        s.remove(f"r{r}c{k}")
for k in range(6):
    s.remove(f"h{k}")
for k in range(4):
    s.remove(f"x{k}")
s.remove("l1", "l2", "l3", "sol_t")
for i, (c, sol) in enumerate(zip(cases, results)):
    ans = ("x ∈ {" + ", ".join(map(str, sorted(sol.xs))) + "}") if sol.xs else "no solution"
    s.box(f"a{i}", 340, 112 + i * 76, f"d = {sol.d}  →  {ans}", sub=c.question, w=900, h=LH,
          style="done" if sol.xs else "red")
s.count(equations=len(cases), solutions=sum(len(r.xs) for r in results))
s.step("Four equations, four outcomes: <b>2, 4, 0 and 1</b> solutions, always exactly d = gcd(a, n) of them or none. "
       "Each answer cost one EXTENDED-EUCLID call, O(lg n) steps, plus d outputs.",
       phase="Done", title="Every question answered", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
