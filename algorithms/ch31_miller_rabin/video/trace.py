"""Animation trace for Miller-Rabin, driven by the real implementation's hook.
Left: the key candidates with the Fermat (PSEUDOPRIME) and Miller-Rabin verdicts.
Right: the WITNESS(a, n) table x_0 = a^u, x_i = x_{i-1}^2 mod n for the round being shown."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from miller_rabin import SplitMix64, load, miller_rabin, pseudoprime  # noqa: E402

cfg = load(HERE.parent / "data" / "key_candidates.json")
cands, S = cfg["candidates"], cfg["rounds"]
LW = [130, 190, 250]
LX0, RX0 = 40, 660
RW = [70, 150, 340]
NAMES = {561: "Carmichael 3·11·17", 1105: "Carmichael 5·13·17", 2047: "23·89", 8911: "Carmichael 7·19·67",
         7921: "89²"}


def lx(c):
    return LX0 + sum(LW[:c]) + 8 * c


def ly(r):
    return 156 + r * 50


def rx(c):
    return RX0 + sum(RW[:c]) + 8 * c


def ry(r):
    return 244 + r * 56


s = Scene("Miller-Rabin primality test")
for c, name in enumerate(["candidate n", "Fermat: 2ⁿ⁻¹ mod n", "MILLER-RABIN(n, 10)"]):
    s.box(f"lh{c}", lx(c), 106, name, w=LW[c], h=40, style="blue")
for r, n in enumerate(cands):
    s.box(f"n{r}", lx(0), ly(r), str(n), w=LW[0], h=44)
    for c in (1, 2):
        s.box(f"v{r}c{c}", lx(c), ly(r), "", w=LW[c], h=44, style="muted")
        s.hide(f"v{r}c{c}")
s.label("q", RX0 + 290, 300, "Which of these are prime?", size=30, anchor="middle", weight=800, style="blue")
s.label("q2", RX0 + 290, 340, "a key generator needs certainty, and checking", size=18, anchor="middle")
s.label("q3", RX0 + 290, 366, "divisors up to √n is hopeless for 1024-bit numbers", size=18, anchor="middle")
s.step(f"A key generator draws random odd numbers and must keep only primes. Here are <b>{len(cands)} candidates</b> "
       f"(small, for illustration). Trial division is far too slow at real key sizes.",
       phase="Problem", title="Screen key candidates for primality", dur=3.8, still=True)

s.remove("q", "q2", "q3")
fermat = [pseudoprime(n) for n in cands]
for r, f in enumerate(fermat):
    s.set(f"v{r}c1", text="= 1 → “prime”" if f else "≠ 1 → composite", style="chosen" if f else "red")
    s.show(f"v{r}c1")
s.label("f1", RX0 + 290, 280, "Fermat: if n is prime, aⁿ⁻¹ ≡ 1 (mod n)", size=22, anchor="middle", weight=800)
s.label("f2", RX0 + 290, 320, "PSEUDOPRIME(n) tests a = 2 only.", size=18, anchor="middle")
s.label("f3", RX0 + 290, 350, "Carmichael numbers pass for every coprime a,", size=18, anchor="middle", style="red")
s.label("f4", RX0 + 290, 376, "so no choice of bases can save the Fermat test.", size=18, anchor="middle", style="red")
s.step(f"The quick Fermat check calls <b>{sum(fermat)}</b> of {len(cands)} candidates prime, yet 561, 1105, 2047 and 8911 "
       f"are composite. A key built on 561 = 3·11·17 would be broken instantly.",
       phase="Fermat test", title="PSEUDOPRIME: fast but fooled", dur=4.0, still=True)

s.remove("f1", "f2", "f3", "f4")
s.label("wt", RX0, 122, "", size=20, weight=800)
s.label("wi", RX0, 156, "", size=17, weight=600, style="blue")
for c, name in enumerate(["i", "xᵢ", "meaning"]):
    s.box(f"rh{c}", rx(c), 186, name, w=RW[c], h=40, style="blue")
for r in range(5):
    for c in range(3):
        s.box(f"w{r}c{c}", rx(c), ry(r), "", w=RW[c], h=48, style="muted")
        s.hide(f"w{r}c{c}")
s.step("Miller-Rabin also hunts for a <b>non-trivial square root of 1</b>: if x² ≡ 1 but x ≢ ±1 (mod n), n cannot be prime. "
       "WITNESS squares its way up to aⁿ⁻¹ and watches every step.",
       phase="Plan", title="WITNESS(a, n): square up to aⁿ⁻¹ and watch", dur=3.6)

rng = SplitMix64(cfg["seed"])
state = {"r": 0}


def meaning(n, run, i):
    x = run.xs[i]
    base = f"{run.a}^{run.u} mod {n}" if i == 0 else f"{run.xs[i - 1]}² mod {n}"
    if run.reason == "sqrt" and i == len(run.xs) - 1:
        return f"{base} = 1, but {run.xs[i - 1]} ≠ ±1 ⇒ composite", "red"
    if run.reason == "fermat" and i == len(run.xs) - 1:
        return f"x_t = aⁿ⁻¹ ≠ 1 ⇒ composite (Fermat)", "red"
    if x == n - 1:
        return f"{base}  (≡ −1)", "blue"
    if x == 1:
        return f"{base}  (= 1)", "done"
    return base, "default"


def fill(n, run, upto):
    for r in range(5):
        for c in range(3):
            s.hide(f"w{r}c{c}")
    s.set("wt", text=f"WITNESS(a = {run.a}, n = {n})")
    s.set("wi", text=f"n − 1 = {n - 1} = 2^{run.t} · {run.u}   (t = {run.t}, u = {run.u})")
    for i in range(min(upto, len(run.xs))):
        text, st = meaning(n, run, i)
        for c, v in enumerate([i, run.xs[i], text]):
            s.set(f"w{i}c{c}", text=str(v), style=st if c else "default")
            s.show(f"w{i}c{c}")


def verdict(r, n, v):
    if v.probably_prime:
        s.set(f"v{r}c2", text=f"prime: {S}/{S} rounds pass", style="done")
    else:
        s.set(f"v{r}c2", text=f"composite (a = {v.witness})", style="red")
    s.show(f"v{r}c2")
    s.set(f"n{r}", style="done" if v.probably_prime else "red")


def hook(n, j, run):
    r = state["r"]
    if j != 1:
        return
    fill(n, run, 99)
    if n == cands[0]:
        for upto in range(1, len(run.xs) + 1):
            fill(n, run, upto)
            if upto == 1:
                cap = (f"Round 1 picks a random base <b>a = {run.a}</b>. {n} − 1 = 2^{run.t}·{run.u}, so start with "
                       f"x₀ = {run.a}^{run.u} mod {n} = <b>{run.xs[0]}</b>.")
            elif upto < len(run.xs):
                cap = f"Square: x{upto} = {run.xs[upto - 1]}² mod {n} = <b>{run.xs[upto]}</b>. Not 1 yet, keep squaring."
            else:
                cap = (f"x{upto - 1} = {run.xs[upto - 1]}: <b>{run.xs[upto - 2]}² ≡ 1</b> but {run.xs[upto - 2]} is neither 1 "
                       f"nor {n - 1}. A prime has only ±1 as square roots of 1, so {n} is <b>composite</b>, in one round.")
            s.step(cap, phase=f"n = {n}", title=f"WITNESS on {n}, the Carmichael number", dur=2.8,
                   still=(upto == len(run.xs)))


for r, n in enumerate(cands):
    state["r"] = r
    s.set(f"n{r}", style="active")
    v = miller_rabin(n, S, rng, on_step=hook)
    verdict(r, n, v)
    run = v.runs[0]
    tag = NAMES.get(n, "")
    if n == cands[0]:
        continue
    if v.probably_prime:
        seq = " → ".join(map(str, run.xs))
        cap = (f"{n}, round 1 with a = {run.a}: {seq}. Reaching 1 only through {n - 1} ≡ −1 (or starting at 1) is what a "
               f"prime must do. All <b>{S} rounds</b> pass: <b>prime</b> (error ≤ 2⁻¹⁰).") if (n - 1) in run.xs or run.xs[0] == 1 else \
              f"{n}: all {S} rounds pass, so <b>prime</b>."
    elif run.reason == "sqrt":
        cap = (f"{n} = {tag}: a = {run.a} gives x = {run.xs[-2]} with {run.xs[-2]}² ≡ 1 (mod {n}), a non-trivial square root. "
               f"<b>Composite</b>, although it fooled the Fermat test.")
    else:
        cap = (f"{n} = {tag}: x_t = {run.a}^{n - 1} mod {n} = {run.xs[-1]} ≠ 1, so Fermat's theorem fails: <b>composite</b>.")
    s.step(cap, phase=f"n = {n}", title=f"MILLER-RABIN({n}, {S})", dur=3.0 if v.probably_prime or n == 2047 else 2.6)
    s.set(f"n{r}", style="done" if v.probably_prime else "red")

for r in range(5):
    for c in range(3):
        s.remove(f"w{r}c{c}")
for c in range(3):
    s.remove(f"rh{c}")
s.remove("wt", "wi")
s.set("v0c2", text="composite (a = 461)")
primes = [n for n, r in zip(cands, range(len(cands))) if s.el[f"v{r}c2"]["style"] == "done"]
fooled = sum(1 for r in range(len(cands)) if fermat[r] and s.el[f"v{r}c2"]["style"] == "red")
s.label("d1", RX0 + 290, 270, "keep for keys: " + ", ".join(map(str, primes)), size=26, anchor="middle", weight=800, style="done")
s.label("d2", RX0 + 290, 315, f"{fooled} composites fooled Fermat, none fooled Miller-Rabin", size=19, anchor="middle", weight=600)
s.label("d3", RX0 + 290, 350, "each composite was caught in round 1; a prime costs 10 rounds", size=17, anchor="middle")
s.count(candidates=len(cands), primes=len(primes))
s.step(f"The key generator keeps <b>{', '.join(map(str, primes))}</b>. The Carmichael numbers and 2047 fooled the Fermat test "
       f"but every composite met a witness in round 1. Each round costs one modular exponentiation: O(s·β³) bit operations.",
       phase="Done", title="Primes found, impostors rejected", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
