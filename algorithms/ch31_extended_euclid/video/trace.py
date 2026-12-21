"""Animation trace for EXTENDED-EUCLID, driven by the real implementation's hook.
One table row per recursive call: a, b and floor(a/b) are filled going down the recursion;
gcd, x and y are filled coming back up, each row from the row below it."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from extended_euclid import extended_euclid, load, mod_inverse  # noqa: E402

key = load(HERE.parent / "data" / "toy_rsa_key.json")
p, q, e = key["p"], key["q"], key["e"]
n, phi = p * q, (p - 1) * (q - 1)
COLS = ["call", "a", "b", "⌊a/b⌋", "gcd", "x", "y"]
CW, RH, HY = 150, 48, 132


def tx(c):
    return row_x(len(COLS), c, CW, 10)


def ty(r):
    return HY + 52 + r * (RH + 8)


s = Scene("Extended Euclid")
cards = [("p", p, "secret prime"), ("q", q, "secret prime"), ("n", n, "public modulus p·q"),
         ("phi", phi, "φ(n) = (p−1)(q−1)"), ("e", e, "public exponent"), ("d", "?", "private exponent")]
for k, (name, v, sub) in enumerate(cards):
    s.box(f"k{k}", row_x(6, k, 180, 16), 250, f"{name if name != 'phi' else 'φ(n)'} = {v}", sub=sub, w=180, h=80,
          style="active" if name == "d" else ("blue" if name in ("e", "phi") else "default"))
s.label("kq", 640, 420, f"find d with  {e} · d ≡ 1 (mod {phi})", size=30, anchor="middle", weight=800, style="blue")
s.step(f"A (toy, insecure) RSA key: the public exponent is e = {e} and φ(n) = {phi}. To decrypt we need the "
       f"<b>private exponent d</b>, the inverse of e modulo φ(n).",
       phase="Problem", title="Find the private key of a toy RSA key", dur=3.6, still=True)

s.remove(*[f"k{k}" for k in range(6)], "kq")
s.label("info", 640, 106, f"toy key:  p = {p},  q = {q},  n = {n},  φ(n) = {phi},  e = {e}", size=18, anchor="middle", weight=600)
for c, name in enumerate(COLS):
    s.box(f"h{c}", tx(c), HY, name, w=CW, h=42, style="blue")
ROWS = 6
for r in range(ROWS):
    for c in range(len(COLS)):
        s.box(f"r{r}c{c}", tx(c), ty(r), "", w=CW, h=RH, style="muted")
        s.hide(f"r{r}c{c}")
s.step(f"EXTENDED-EUCLID(a, b) returns the gcd <b>and</b> x, y with a·x + b·y = gcd. Call it on ({e}, {phi}): "
       f"if the gcd is 1, then {e}·x ≡ 1 (mod {phi}) and x is our d.",
       phase="Plan", title=f"EXTENDED-EUCLID({e}, {phi})", dur=3.4)

state = {"down": 0}


def calm():
    for r in range(ROWS):
        for c in range(len(COLS)):
            if s.el[f"r{r}c{c}"]["o"] and s.el[f"r{r}c{c}"]["style"] in ("active", "blue", "chosen"):
                s.set(f"r{r}c{c}", style="default")


def hook(event, a, b, depth, res=None):
    calm()
    if event == "down":
        state["down"] += 1
        vals = [f"#{depth + 1}", a, b, a // b if b else "—"]
        for c, v in enumerate(vals):
            s.set(f"r{depth}c{c}", text=str(v), style="active")
            s.show(f"r{depth}c{c}")
        if depth > 0:
            s.set(f"r{depth - 1}c2", style="blue")
        s.count(calls=state["down"])
        if b == 0:
            cap = f"b = 0: the base case. gcd({a}, 0) = {a}, and {a} = {a}·<b>1</b> + 0·<b>0</b>."
        elif depth == 0:
            cap = f"Going down exactly like EUCLID: ({a}, {b}) → ({b}, {a % b}). Keep the quotient ⌊{a}/{b}⌋ = <b>{a // b}</b> for the way back."
        else:
            cap = f"EXTENDED-EUCLID({a}, {b}): quotient ⌊{a}/{b}⌋ = <b>{a // b}</b>, next call on ({b}, {a % b})."
        s.step(cap, phase="Recurse down", title="Going down: same pairs as EUCLID", dur=1.9 if depth else 2.6,
               still=False)
    else:
        d, x, y = res
        for c, v in zip((4, 5, 6), res):
            s.set(f"r{depth}c{c}", text=str(v), style="chosen")
            s.show(f"r{depth}c{c}")
        if b == 0:
            cap = f"Base case returns <b>(gcd, x, y) = ({d}, {x}, {y})</b>. Now unwind, one row up at a time."
        else:
            x1, y1 = s.el[f"r{depth + 1}c5"]["text"], s.el[f"r{depth + 1}c6"]["text"]
            s.set(f"r{depth + 1}c5", style="blue")
            s.set(f"r{depth + 1}c6", style="blue")
            s.set(f"r{depth}c3", style="blue")
            cap = (f"From the row below (x′ = {x1}, y′ = {y1}): x = y′ = <b>{x}</b>, y = x′ − ⌊{a}/{b}⌋·y′ = "
                   f"{x1} − {a // b}·({y1}) = <b>{y}</b>. Check: {a}·({x}) + {b}·({y}) = {a * x + b * y}.")
        s.step(cap, phase="Unwind", title="Coming back up: x = y′,  y = x′ − ⌊a/b⌋·y′",
               dur=2.0 if b == 0 else 3.0, still=(depth == 2))


g, x, y = extended_euclid(e, phi, on_step=hook)
d = mod_inverse(e, phi)
calm()
for c in (4, 5, 6):
    s.set(f"r0c{c}", style="done")
s.label("eq", 640, 548, f"{e} · ({x}) + {phi} · {y} = {e * x + phi * y}   ⇒   d = {x} mod {phi} = {d}",
        size=22, anchor="middle", weight=800, style="done")
s.step(f"Top row: <b>{e}·({x}) + {phi}·{y} = 1</b>, so {e}·({x}) ≡ 1 (mod {phi}). x is negative, so add φ(n): "
       f"d = {x} + {phi} = <b>{d}</b>.", phase="Inverse", title="Read the inverse from the top row", dur=3.4, still=True)

for r in range(ROWS):
    for c in range(len(COLS)):
        s.hide(f"r{r}c{c}")
for c in range(len(COLS)):
    s.hide(f"h{c}")
s.remove("eq", "info")
for k, (name, v, sub) in enumerate(cards):
    s.box(f"f{k}", row_x(6, k, 180, 16), 220, f"{name if name != 'phi' else 'φ(n)'} = {d if name == 'd' else v}", sub=sub,
          w=180, h=80, style="done" if name == "d" else "default")
s.label("chk1", 640, 380, f"{e} × {d} = {e * d} = {e * d // phi} × {phi} + 1", size=26, anchor="middle", weight=800, style="done")
m = 65
c_ = pow(m, e, n)
s.label("chk2", 640, 430, f"test message m = {m}:  {m}^{e} mod {n} = {c_},   {c_}^{d} mod {n} = {pow(c_, d, n)}", size=20,
        anchor="middle", weight=600)
s.label("chk3", 640, 470, "toy size for teaching: real RSA uses primes of 1024+ bits and padding (OAEP/PSS)", size=16,
        anchor="middle")
s.step(f"The private exponent is <b>d = {d}</b>: {e}·{d} leaves remainder 1 on division by {phi}. Encrypting {m} and "
       f"decrypting with d gives {m} back. {state['down']} calls, O(lg φ) steps.",
       phase="Done", title="Private exponent found", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
