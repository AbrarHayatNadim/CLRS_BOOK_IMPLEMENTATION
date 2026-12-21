"""Animation trace for RSA, driven by the real implementation (key generation hook, then the
real encrypt / decrypt / sign / verify calls). Right: the key as it is built. Left: a table for
the current phase (prime search, encryption, signature)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from rsa import (blocks_to_text, decrypt, digest_int, encrypt, generate_keys, load, sign,  # noqa: E402
                 text_to_blocks, verify)

DATA = HERE.parent / "data"
cfg = load(DATA / "rsa_setup.json")
KX, KW, KH = 900, 330, 54
KEYS = ["p", "q", "n", "phi", "e", "d"]
KLAB = {"p": "secret prime p", "q": "secret prime q", "n": "public modulus n = p·q", "phi": "φ(n) = (p−1)(q−1), secret",
        "e": "public exponent e", "d": "private exponent d = e⁻¹ mod φ"}


def ky(i):
    return 108 + i * (KH + 10)


def tx(widths, c, x0=40, gap=8):
    return x0 + sum(widths[:c]) + gap * c


def ty(r, y0=166, h=50):
    return y0 + r * (h + 8)


s = Scene("RSA")
s.box("task1", 140, 150, f"Encrypt “{cfg['message']}”", sub="payment instruction to the bank's server: only the bank can read it",
      w=1000, h=86)
s.box("task2", 140, 260, "Sign app_update_manifest.txt (v2.4.1)",
      sub="phones must reject any update that was not signed by the bank", w=1000, h=86)
s.label("warn", 640, 420, "Toy key: primes below 4000, so n can be factored instantly. Real RSA: 2048+ bit n,", size=18,
        anchor="middle", weight=600, style="red")
s.label("warn2", 640, 448, "a secure random generator, and OAEP / PSS padding. This shows the arithmetic only.", size=18,
        anchor="middle", weight=600, style="red")
s.step("A bank needs two things from one key pair: <b>confidentiality</b> (encrypt an instruction with the public key) "
       "and <b>authenticity</b> (sign an app update with the private key).",
       phase="Problem", title="Encrypt a payment instruction and sign an app update", dur=3.8, still=True)

s.remove("task1", "task2", "warn", "warn2")
for i, k in enumerate(KEYS):
    s.box(f"k_{k}", KX, ky(i), "?", sub=KLAB[k], w=KW, h=KH, style="muted")
W1 = [90, 170, 520]
for c, name in enumerate(["prime", "candidate", "MILLER-RABIN(candidate, 20)"]):
    s.box(f"ph{c}", tx(W1, c), 110, name, w=W1[c], h=44, style="blue")
for r in range(6):
    for c in range(3):
        s.box(f"pr{r}c{c}", tx(W1, c), ty(r), "", w=W1[c], h=50, style="muted")
        s.hide(f"pr{r}c{c}")
s.step(f"Key generation: draw random odd numbers in [{cfg['prime_min']}, {cfg['prime_max']}) and keep the first that "
       f"passes the Miller-Rabin test; do it twice, for p and q. (Seeded SplitMix64, so Python and Java agree.)",
       phase="Key generation", title="Step 1: find two random primes", dur=3.6)

state = {"row": 0}


def hook(event, *args):
    if event == "candidate":
        which, c, ok, w = args
        r = state["row"]
        state["row"] += 1
        for rr in range(r):
            for cc in range(3):
                if s.el[f"pr{rr}c{cc}"]["style"] == "active":
                    s.set(f"pr{rr}c{cc}", style="default")
        verdict = "probably prime ✓" if ok else f"composite: base a = {w} is a witness"
        for cc, v in enumerate([which, c, verdict]):
            s.set(f"pr{r}c{cc}", text=str(v), style=("done" if ok else "red") if cc == 2 else "active")
            s.show(f"pr{r}c{cc}")
        if ok:
            s.set(f"k_{which}", text=f"{which} = {c}", style="chosen")
            cap = (f"{c} survives 20 random Miller-Rabin rounds: <b>{which} = {c}</b>. A composite survives a round with "
                   f"probability at most 1/2, so 20 rounds leave at most 2⁻²⁰.")
        else:
            cap = (f"Candidate {c}: WITNESS({w}, {c}) finds a contradiction to Fermat's little theorem or a non-trivial "
                   f"square root of 1, so {c} is <b>composite</b>. Draw again.")
        s.step(cap, phase="Key generation", dur=2.8, still=False)
    elif event == "key":
        pass


key = generate_keys(cfg["seed"], cfg["prime_min"], cfg["prime_max"], cfg["e"], cfg["miller_rabin_rounds"], on_step=hook)
for k in ("p", "q"):
    s.set(f"k_{k}", style="default")
for r in range(state["row"]):
    for c in range(2):
        s.set(f"pr{r}c{c}", style="default")
s.set("k_n", text=f"n = {key.n}", style="chosen")
s.set("k_phi", text=f"φ = {key.phi}", style="chosen")
s.step(f"n = {key.p} × {key.q} = <b>{key.n}</b> goes public. φ(n) = {key.p - 1} × {key.q - 1} = {key.phi} stays secret: "
       f"computing it from n alone requires factoring n.", phase="Key generation", title="Step 2: n and φ(n)", dur=3.2)
s.set("k_n", style="blue")
s.set("k_phi", style="default")
s.set("k_e", text=f"e = {key.e}", style="blue")
s.set("k_d", text=f"d = {key.d}", style="chosen")
s.step(f"Public exponent <b>e = {key.e}</b> (2¹⁶ + 1, the usual choice), coprime to φ. EXTENDED-EUCLID gives the private "
       f"<b>d = {key.d}</b>, with e·d ≡ 1 (mod φ). Public key (e, n), secret key (d, n).",
       phase="Key generation", title="Step 3: e and d = e⁻¹ mod φ(n)", dur=3.6, still=True)

# ------------------------------------------------------------------ encryption
for r in range(6):
    for c in range(3):
        s.remove(f"pr{r}c{c}")
for c in range(3):
    s.remove(f"ph{c}")
s.set("k_d", style="default")
W2 = [96, 110, 200, 200, 96]
blocks = text_to_blocks(cfg["message"])
text = cfg["message"] + (" " if len(cfg["message"]) % 2 else "")
for c, name in enumerate(["text", "m", "c = mᵉ mod n", "cᵈ mod n", "text"]):
    s.box(f"eh{c}", tx(W2, c), 110, name, w=W2[c], h=44, style="blue")
for r, m in enumerate(blocks):
    vals = [f"“{text[2 * r:2 * r + 2]}”", m, "", "", ""]
    for c, v in enumerate(vals):
        s.box(f"e{r}c{c}", tx(W2, c), ty(r), str(v), w=W2[c], h=50, style="default" if c < 2 else "muted")
        if c >= 2:
            s.hide(f"e{r}c{c}")
s.step(f"Encode the instruction as numbers below n: two ASCII bytes per block, “PA” = 80·256 + 65 = <b>{blocks[0]}</b>. "
       f"{len(blocks)} blocks.", phase="Encrypt", title="Encrypt with the public key (e, n)", dur=3.2)
cipher = [encrypt(m, key.e, key.n) for m in blocks]
for r, c in enumerate(cipher):
    s.set(f"e{r}c2", text=str(c), style="chosen")
    s.show(f"e{r}c2")
s.set("k_e", style="active")
s.set("k_n", style="active")
s.step(f"Anyone with the public key computes c = mᵉ mod n by repeated squaring: {blocks[0]} → <b>{cipher[0]}</b>. "
       f"Without d, the ciphertext reveals nothing useful (for a real-size n).",
       phase="Encrypt", dur=3.4, still=True)
plain = [decrypt(c, key.d, key.n) for c in cipher]
for r, m in enumerate(plain):
    s.set(f"e{r}c2", style="default")
    s.set(f"e{r}c3", text=str(m), style="done")
    s.set(f"e{r}c4", text=f"“{blocks_to_text([m])}”", style="done")
    s.show(f"e{r}c3", f"e{r}c4")
s.set("k_e", style="blue")
s.set("k_n", style="blue")
s.set("k_d", style="active")
s.step(f"The bank decrypts with its secret d: cᵈ mod n gives back every block, “<b>{blocks_to_text(plain)}</b>”. "
       f"This works because mᵉᵈ ≡ m (mod n) whenever e·d ≡ 1 (mod φ(n)).",
       phase="Decrypt", title="Decrypt with the secret key (d, n)", dur=3.6)
s.label("pad", 40 + 470, 470, "textbook RSA is deterministic: equal blocks give equal ciphertexts, so real systems add OAEP padding",
        size=15, anchor="middle", style="red")
s.step("A caution worth knowing: <b>textbook RSA is deterministic</b>, so an eavesdropper could spot repeated blocks or "
       "test guesses. Real systems encrypt one random padded block (OAEP), usually a session key.",
       phase="Decrypt", dur=3.4)

# ------------------------------------------------------------------ signature
for r in range(len(blocks)):
    for c in range(5):
        s.remove(f"e{r}c{c}")
for c in range(5):
    s.remove(f"eh{c}")
s.remove("pad")
s.set("k_d", style="default")
doc = (DATA / cfg["update_file"]).read_bytes()
h = digest_int(doc, key.n)
sigma = sign(h, key.d, key.n)
bad = doc.replace(b"2.4.1", b"2.4.2")
h2 = digest_int(bad, key.n)
s.box("doc", 40, 112, "app_update_manifest.txt", sub="version: 2.4.1 · build: 2026-12-18", w=400, h=70)
s.box("hash", 470, 112, f"h = {h}", sub="SHA-256(file) mod n", w=380, h=70, style="blue")
s.edge("dh", "doc", "hash", directed=True)
s.step(f"To sign the update, the bank hashes the manifest with SHA-256 and reduces it mod n: <b>h = {h}</b>. "
       f"(Real signatures encode the full hash with PSS instead.)", phase="Sign", title="Sign the app update with d", dur=3.2)
s.box("sig", 470, 220, f"σ = {sigma}", sub="σ = hᵈ mod n (needs the secret d)", w=380, h=70, style="chosen")
s.edge("hs", "hash", "sig", directed=True, label="private d")
s.set("k_d", style="active")
s.step(f"Signature σ = hᵈ mod n = <b>{sigma}</b>. Only the holder of d can produce it; it ships with the update.",
       phase="Sign", dur=3.0)
s.set("k_d", style="default")
s.set("k_e", style="active")
ok = verify(h, sigma, key.e, key.n)
s.box("ver", 470, 330, f"σᵉ mod n = {pow(sigma, key.e, key.n)} = h  ✓", sub="phone checks with the public key: accept",
      w=380, h=70, style="done" if ok else "red")
s.edge("sv", "sig", "ver", directed=True, label="public e")
bad_ok = verify(h2, sigma, key.e, key.n)
s.box("bad", 40, 330, "tampered: version 2.4.2", sub=f"h′ = {h2} ≠ σᵉ mod n  ✗  reject", w=400, h=70,
      style="done" if bad_ok else "red")
s.step(f"Each phone computes σᵉ mod n = {h}, equal to the hash of the file it received: <b>accept</b>. "
       f"Change one character (2.4.1 → 2.4.2) and the hash becomes {h2}: <b>reject</b>.",
       phase="Verify", title="Verify with the public key (e, n)", dur=3.8, still=True)

for k in KEYS:
    s.set(f"k_{k}", style="done" if k in ("n", "e") else "default")
for x in ("doc", "hash", "sig", "ver", "bad"):
    s.remove(x)
s.remove("dh", "hs", "sv")
s.box("r1", 40, 140, f"“{cfg['message']}” → {len(cipher)} ciphertext blocks → “{blocks_to_text(plain)}”",
      sub="encrypt with public (e, n), decrypt with secret (d, n)", w=810, h=80, style="done")
s.box("r2", 40, 250, f"update signature σ = {sigma}: valid ✓, tampered copy rejected ✗",
      sub="sign with secret (d, n), verify with public (e, n)", w=810, h=80, style="done")
s.box("r3", 40, 360, f"{len(key.tried)} candidates tested to find p = {key.p}, q = {key.q}",
      sub="built only from EXTENDED-EUCLID, MODULAR-EXPONENTIATION and MILLER-RABIN", w=810, h=80)
s.count(candidates=len(key.tried), blocks=len(blocks))
s.step(f"One key pair, both jobs: the instruction decrypts to “<b>{blocks_to_text(plain)}</b>” and the update signature "
       f"<b>verifies</b>, while a tampered manifest fails. RSA is just Chapter 31's algorithms put together.",
       phase="Done", title="Encrypted, decrypted, signed, verified", dur=4.4, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
