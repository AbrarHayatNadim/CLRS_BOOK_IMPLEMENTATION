"""Animation trace for Rabin-Karp, driven by the real implementation's hook.
Row 1: the digit stream (text T) with the current window. Row 2: the blacklisted fragment (pattern P).
Row 3: the rolling hash t_s = window mod q for every shift; hits equal p."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from rabin_karp import Stats, digit_value, load, rabin_karp_matcher  # noqa: E402

cfg = load(HERE.parent / "data" / "reference_scan.txt")
T, P, d, q = cfg["text"], cfg["pattern"], int(cfg["radix"]), int(cfg["modulus"])
n, m = len(T), len(P)
BW, GAP, TY, PY, HY = 60, 4, 150, 268, 430


def x(i):
    return row_x(n, i, BW, GAP)


s = Scene("Rabin-Karp matching")
for i, ch in enumerate(T):
    s.box(f"t{i}", x(i), TY, ch, w=BW, h=60, tag=str(i))
s.label("tl", x(0), TY - 16, f"digit stream of a transfer reference (text T, n = {n})", size=15, weight=700)
for k, ch in enumerate(P):
    s.box(f"p{k}", x(k), PY, ch, w=BW, h=60, style="blue")
s.label("pl", x(0), PY + 84, f"blacklisted fragment (pattern P, m = {m})", size=15, weight=700, style="blue")
s.step(f"An anti-mule filter checks whether transfer references contain <b>{P}</b>, part of a blacklisted "
       f"mule account. Comparing all {m} digits at every shift is wasteful.", phase="Problem",
       title="Scan a transfer reference for a blacklisted fragment", dur=3.4, still=True)
s.step(f"Idea: read each {m}-digit window as a number and keep it <b>mod {q}</b>. Compare digits only when "
       f"the window's remainder equals the fragment's. Moving the window costs O(1).", phase="Plan",
       title="Fingerprint every window with a number mod q", dur=3.4)

st = Stats()
state = {"t": None}
SLOW = {0, 1}


def hook(event, *a):
    if event == "pre":
        p, t0, h = a
        state.update(p=p, h=h)
        s.set("pl", text=f"blacklisted fragment P:  {P} mod {q} = {p}")
        s.label("hl", x(0), HY - 14, f"t_s = window value mod {q}   (hit when t_s = p = {p})", size=15, weight=700)
        for sh in range(n - m + 1):
            s.box(f"h{sh}", x(sh), HY, "", w=BW, h=46, style="muted", tag=f"s={sh}")
        s.step(f"Preprocessing with Horner's rule: p = {P} mod {q} = <b>{p}</b>, and h = {d}^{m - 1} mod {q} = "
               f"<b>{h}</b>, the weight of the digit that leaves each window.", phase="Preprocess",
               title="Preprocess: p = P mod q and h = d^(m-1) mod q", dur=3.4)
        return
    sh, t, hit, ok = a
    p, h = state["p"], state["h"]
    for i in range(n):
        s.set(f"t{i}", style="active" if sh <= i < sh + m else "default")
    for k in range(m):
        s.set(f"p{k}", x=x(sh + k), style="blue")
    if "win" not in s.el:
        s.rect("win", x(sh) - 8, TY - 8, m * (BW + GAP) - GAP + 16, 76, style="active", label="")
    s.set("win", x=x(sh) - 8)
    if sh > 0:
        s.set(f"h{sh - 1}", style=s.el[f"h{sh - 1}"]["style"] if s.el[f"h{sh - 1}"]["style"] in ("done", "red") else "default")
    s.set(f"h{sh}", text=str(t), style="active")
    win = T[sh:sh + m]
    if hit:
        res = "done" if ok else "red"
        s.set(f"h{sh}", style=res)
        for k in range(m):
            same = T[sh + k] == P[k]
            s.set(f"p{k}", style="done" if same else "red")
            s.set(f"t{sh + k}", style="done" if same else "red")
            if not same:
                break
    s.count(shift=sh, **{"hash hits": st.hash_hits, "spurious": len(st.spurious), "digit checks": st.comparisons})
    if sh == 0:
        cap = (f"Shift 0: the first window {win} mod {q} = <b>{t}</b>, also by Horner's rule. "
               f"{t} ≠ p = {p}, so the window cannot be the fragment: no digit is compared.")
        s.step(cap, phase="Shift 0", title=f"Shift 0: window {win}", dur=3.2)
    elif sh == 1:
        old, new, prev = digit_value(T[0]), digit_value(T[m]), state["t"]
        cap = (f"Roll the window: drop {old}, append {new}. t₁ = ({d}·({prev} − {old}·{h}) + {new}) mod {q} = "
               f"<b>{t}</b>. One multiply and add, not {m} digits. {t} ≠ {p}: skip.")
        s.step(cap, phase="Shift 1", title=f"Rolling update: {T[0:m]} → {win}", dur=3.8, still=True)
    elif hit and not ok:
        cap = (f"Shift {sh}: {win} mod {q} = <b>{t}</b> = p, a hash hit, so compare digits. "
               f"They differ: a <b>spurious hit</b>. Two different numbers share a remainder mod {q}.")
        s.step(cap, phase=f"Shift {sh}", title=f"Shift {sh}: spurious hit on {win}", dur=3.6,
               still=sh == st.spurious[0])
    elif ok:
        cap = (f"Shift {sh}: {win} mod {q} = {t} = p, and all {m} digits agree. <b>Real match at shift {sh}</b>: "
               f"the reference contains the blacklisted fragment, so the transfer is held.")
        s.step(cap, phase=f"Shift {sh}", title=f"Shift {sh}: verified match", dur=3.8, still=True)
    else:
        cap = f"Shift {sh}: {win} mod {q} = {t} ≠ {p}. Rolled in O(1), rejected without reading digits."
        s.step(cap, phase=f"Shift {sh}", title=f"Shift {sh}: window {win}", dur=1.8)
    state["t"] = t
    if hit:
        for k in range(m):
            s.set(f"p{k}", style="blue")


shifts = rabin_karp_matcher(T, P, d, q, st, on_step=hook)
s.remove("win")
for i in range(n):
    s.set(f"t{i}", style="done" if any(a <= i < a + m for a in shifts) else "muted")
for k in range(m):
    s.set(f"p{k}", x=x(shifts[0] + k), style="done")
for sh in range(n - m + 1):
    if s.el[f"h{sh}"]["style"] == "active":
        s.set(f"h{sh}", style="default")
s.step(f"{n - m + 1} windows, but digits were read only at {st.hash_hits} hash hits: <b>1 real match (shift "
       f"{', '.join(map(str, shifts))})</b>, {len(st.spurious)} spurious (shifts {', '.join(map(str, st.spurious))}), "
       f"{st.comparisons} digit checks. A large prime q makes spurious hits rare.",
       phase="Done", title="Fragment found: hold the transfer", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
