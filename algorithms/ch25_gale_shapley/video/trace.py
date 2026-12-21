"""Animation trace for the Gale-Shapley algorithm, driven by the real implementation's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from gale_shapley import NIL, blocking_pairs, gale_shapley, load  # noqa: E402

inst = load(HERE.parent / "data" / "preferences.csv")
R, H = inst.residents, inst.hospitals
PR, PH = inst.pref_res, inst.pref_hosp
n = len(R)
ROWS = [150, 245, 340, 435, 530]
LX, RX, BW, BH = 280, 860, 140, 58
ORD = ["1st", "2nd", "3rd", "4th", "5th"]
tried = [0] * n


def rlist(p):
    return "  ".join(("×" if k < tried[p] else "") + H[h] for k, h in enumerate(PR[p]))


s = Scene("Gale-Shapley algorithm")
for p in range(n):
    s.box("r" + R[p], LX, ROWS[p] - BH / 2, R[p], sub="free", w=BW, h=BH)
    s.label("pr" + R[p], LX - 14, ROWS[p] + 5, rlist(p), size=13, anchor="end", weight=600)
for h in range(n):
    s.box("h" + H[h], RX, ROWS[h] - BH / 2, H[h], sub="no resident yet", w=BW, h=BH)
    s.label("ph" + H[h], RX + BW + 14, ROWS[h] + 5, " ".join(R[p] for p in PH[h]), size=12, weight=600)
s.label("hl", LX + BW / 2, 104, "Residents (propose)", size=15, weight=700, anchor="middle")
s.label("hr", RX + BW / 2, 104, "Hospitals", size=15, weight=700, anchor="middle")
s.label("hl2", LX - 14, 104, "ranking, best first", size=13, anchor="end", style="muted")
s.label("hr2", RX + BW + 14, 104, "ranking, best first", size=13, style="muted")
s.count(proposals=0, engaged=0)
s.step("Five new doctors and five hospitals, each with one house-officer post. Everyone ranks the other side. "
       "Find a matching that is <b>stable</b>: no doctor and hospital who both prefer each other to their match.",
       phase="Problem", title="Match residents to hospitals", dur=4.2, still=True)
s.step("Gale-Shapley: a free resident proposes to the best hospital not yet tried. A hospital keeps the better "
       "of its current resident and the newcomer; the other one becomes free again.",
       phase="Plan", title="Propose, hold the best, reject the rest", dur=3.6)

st = {"k": 0, "eng": 0, "first_switch": True, "first_reject": True}


def hook(event, p, h, other):
    st["k"] += 1
    tried[p] += 1
    rp, hh = R[p], H[h]
    rk = ORD[PR[p].index(h)]
    s.set("pr" + rp, text=rlist(p))
    for q in range(n):
        s.set("r" + R[q], style="default")
    for x in range(n):
        s.set("h" + H[x], style="default")
    s.edge(f"e{p}_{h}", "r" + rp, "h" + hh, directed=True, style="active")
    s.set("r" + rp, style="active")
    s.set("h" + hh, style="active")
    still = False
    if event == "engage":
        st["eng"] += 1
        s.set("r" + rp, sub=f"holds {hh}")
        s.set("h" + hh, sub=f"holds {rp}")
        msg = f"<b>{rp}</b> proposes to their {rk} choice <b>{hh}</b>. {hh} has nobody yet, so it provisionally accepts."
    elif event == "switch":
        old = R[other]
        s.remove(f"e{other}_{h}")
        s.set("r" + old, sub="free", style="red")
        s.set("r" + rp, sub=f"holds {hh}")
        s.set("h" + hh, sub=f"holds {rp}")
        a, b = PH[h].index(p) + 1, PH[h].index(other) + 1
        msg = (f"<b>{rp}</b> proposes to {rk} choice <b>{hh}</b>. {hh} ranks {rp} #{a}, above {old} (#{b}): it "
               f"<b>trades up</b> and {old} is free again.")
        still = st["first_switch"]
        st["first_switch"] = False
    else:
        old = R[other]
        s.set(f"e{p}_{h}", style="red")
        s.set("r" + rp, style="red", sub="free")
        a, b = PH[h].index(p) + 1, PH[h].index(other) + 1
        msg = (f"<b>{rp}</b> tries {rk} choice <b>{hh}</b>, but {hh} ranks its current resident {old} #{b}, above "
               f"{rp} (#{a}): <b>rejected</b>. {rp} will try the next hospital on the list.")
        still = st["first_reject"]
        st["first_reject"] = False
    s.count(proposals=st["k"], engaged=st["eng"])
    s.step(msg, phase=f"Proposal {st['k']}", title="Residents propose in order of preference",
           dur=3.2 if event != "engage" else 2.6, still=still)
    if event == "reject":
        s.remove(f"e{p}_{h}")
    else:
        s.set(f"e{p}_{h}", style="done")


partner, k = gale_shapley(PR, PH, on_step=hook)
assert not blocking_pairs(PR, PH, partner)
for q in range(n):
    s.set("r" + R[q], style="done")
    s.set("h" + H[q], style="done")
# examine one tempting pair: a resident and the hospital she ranked above her match
p0 = 0
h0 = PR[p0][0]
cur = partner.index(h0)
s.set("r" + R[p0], style="blue")
s.set("h" + H[h0], style="blue")
s.edge("try", "r" + R[p0], "h" + H[h0], directed=True, style="blue", label="block?", bend=-30)
s.step(f"Stable? {R[p0]} would rather be at {H[h0]} than at {H[partner[p0]]}, but {H[h0]} ranks its resident "
       f"{R[cur]} #{PH[h0].index(cur) + 1}, above {R[p0]} (#{PH[h0].index(p0) + 1}). Not a blocking pair; checking every "
       f"pair this way finds <b>none</b>.", phase="Check", title="No blocking pair: the matching is stable", dur=4.0)
s.remove("try")
s.set("r" + R[p0], style="done")
s.set("h" + H[h0], style="done")
got = ", ".join(f"{R[q]}→{H[partner[q]]}" for q in range(n))
s.step(f"Stable matching after <b>{k} proposals</b>: {got}. It is <b>resident-optimal</b>: no stable matching gives "
       f"any resident a better hospital (hospital-proposing would favour the hospitals instead).",
       phase="Done", title="Stable, resident-optimal matching", dur=4.6, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
