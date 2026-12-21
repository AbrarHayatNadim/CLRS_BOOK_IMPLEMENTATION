"""Animation trace for modular exponentiation by repeated squaring, driven by the real
implementation's hook. A horizontal table with one column per bit of the exponent:
the bit, the exponent prefix c read so far, and the running value a^c mod n."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from modular_exponentiation import Stats, load, modular_exponentiation  # noqa: E402

job = load(HERE.parent / "data" / "decrypt_job.json")
n, e, d_exp, ct = job["n"], job["e"], job["d"], job["ciphertext"]
k = d_exp.bit_length()
LX, LW, X0, CW, GAP = 30, 136, 176, 84, 6
ROWS = [("bit i", 128, 40), ("bᵢ", 180, 54), ("c so far", 246, 54), ("aᶜ mod n", 312, 54)]


def cx(col):
    return X0 + col * (CW + GAP)


s = Scene("Modular exponentiation")
cards = [("ciphertext", f"{ct}", "c from the network"), ("exponent", f"{d_exp}", "private key d"),
         ("modulus", f"{n}", "n = 61 × 53"), ("message", "?", "m = c^d mod n")]
for j, (name, v, sub) in enumerate(cards):
    s.box(f"k{j}", row_x(4, j, 250, 24), 200, v, sub=sub if name == "message" else f"{name}: {sub}", w=250, h=86,
          style="active" if v == "?" else "default")
s.label("naive", 640, 380, f"naive: multiply by {ct} again and again, {d_exp - 1} multiplications", size=22,
        anchor="middle", weight=600, style="red")
s.label("toy", 640, 420, "toy key for teaching; real RSA moduli have 2048+ bits, where the naive way is hopeless",
        size=17, anchor="middle")
s.step(f"A server receives RSA ciphertext <b>{ct}</b> and must decrypt it: m = {ct}^{d_exp} mod {n}. "
       f"Multiplying {d_exp - 1} times is slow; with 2048-bit exponents it is impossible.",
       phase="Problem", title="Decrypt an RSA message: m = c^d mod n", dur=3.8, still=True)

s.remove(*[f"k{j}" for j in range(4)], "naive", "toy")
for r, (name, y, h) in enumerate(ROWS):
    s.box(f"L{r}", LX, y, name, w=LW, h=h, style="blue")
bits = [(d_exp >> i) & 1 for i in range(k - 1, -1, -1)]
for col, bit in enumerate(bits):
    i = k - 1 - col
    s.box(f"b{col}_0", cx(col), ROWS[0][1], str(i), w=CW, h=ROWS[0][2], style="blue")
    s.box(f"b{col}_1", cx(col), ROWS[1][1], str(bit), w=CW, h=ROWS[1][2], style="chosen" if bit else "default")
    for r in (2, 3):
        s.box(f"b{col}_{r}", cx(col), ROWS[r][1], "", w=CW, h=ROWS[r][2], style="muted")
        s.hide(f"b{col}_{r}")
s.label("op1", 640, 440, f"{d_exp} = {d_exp:b} in binary: {k} bits, {sum(bits)} of them 1", size=24, anchor="middle", weight=800)
s.label("op2", 640, 485, "for each bit, left to right:  square;  if the bit is 1, also multiply by a", size=19,
        anchor="middle", weight=600, style="blue")
s.step(f"Write the exponent in binary: <b>{d_exp:b}</b>. Read it left to right. Each bit doubles the exponent so far "
       f"(square); a 1 bit adds one more (multiply by {ct}).",
       phase="Plan", title="Repeated squaring over the bits of the exponent", dur=3.6)

st = Stats()
state = {"col": 0, "prev": 1}


def hook(i, bit, c, d):
    col = state["col"]
    state["col"] += 1
    prev = state["prev"]
    state["prev"] = d
    for cc in range(col):
        for r in (2, 3):
            s.set(f"b{cc}_{r}", style="default")
        s.set(f"b{cc}_0", style="blue")
    s.set(f"b{col}_0", style="active")
    s.set(f"b{col}_2", text=str(c), style="active")
    s.set(f"b{col}_3", text=str(d), style="chosen")
    s.show(f"b{col}_2", f"b{col}_3")
    sq = prev * prev % n
    if bit:
        s.set("op1", text=f"{prev}² mod {n} = {sq},   {sq} × {ct} mod {n} = {d}", style="default")
    else:
        s.set("op1", text=f"{prev}² mod {n} = {d}", style="default")
    s.set("op2", text=f"invariant:  value = {ct}^{c} mod {n}", style="blue")
    s.count(squarings=st.squarings, multiplications=st.multiplications)
    if col < 4:
        if bit:
            cap = (f"Bit {i} is <b>1</b>: square ({prev}² mod {n} = {sq}), then multiply by {ct}: "
                   f"<b>{d}</b> = {ct}^{c} mod {n}. The exponent so far is c = {c}.")
        else:
            cap = (f"Bit {i} is <b>0</b>: only square. c doubles to {c} and the value becomes "
                   f"{prev}² mod {n} = <b>{d}</b>.")
        s.step(cap, phase=f"Bit {i}", title="Square, and multiply on a 1 bit", dur=3.2, still=(col == 2))
    elif i > 0:
        s.step(f"Bit {i} = {bit}: c = {c}, value <b>{d}</b>. Every intermediate stays below n = {n}, "
               f"so numbers never blow up.", phase=f"Bit {i}", dur=1.8)
    else:
        s.step(f"Last bit (i = {i}) is {bit}: c = {c}, the full exponent, so the value is {ct}^{d_exp} mod {n} = <b>{d}</b>.",
               phase=f"Bit {i}", dur=3.0, still=True)


m = modular_exponentiation(ct, d_exp, n, st, on_step=hook)
for col in range(k):
    for r in (2, 3):
        s.set(f"b{col}_{r}", style="default")
    s.set(f"b{col}_0", style="blue")
s.set(f"b{k - 1}_3", style="done")
check = modular_exponentiation(m, e, n)
s.set("op1", text=f"message m = {m}   (check: {m}^{e} mod {n} = {check})", style="done")
s.set("op2", text=f"{st.squarings} squarings + {st.multiplications} multiplications = {st.squarings + st.multiplications} "
                  f"operations instead of {d_exp - 1}", style="blue")
s.count(squarings=st.squarings, multiplications=st.multiplications)
s.step(f"The plaintext is <b>m = {m}</b>; re-encrypting with the public exponent {e} gives {check} back. "
       f"<b>{st.squarings + st.multiplications} modular multiplications</b> instead of {d_exp - 1}: O(lg b) instead of O(b).",
       phase="Done", title="Message decrypted", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
