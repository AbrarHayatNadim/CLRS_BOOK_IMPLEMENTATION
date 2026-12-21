"""Animation trace for the array stack, driven by the real bracket checker's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from stack import check_brackets, load  # noqa: E402

formulas = load(HERE.parent / "data" / "formulas.txt")
CAP, SW, SY, FY = 8, 92, 340, 150
s = Scene("Stack")


def tokens(f):
    """Split a formula into bracket characters and runs of other text: [(start, text)]."""
    out, cur, start = [], "", 0
    for k, ch in enumerate(f):
        if ch in "()[]{}":
            if cur:
                out.append((start, cur)); cur = ""
            out.append((k, ch))
        else:
            if not cur:
                start = k
            cur += ch
    if cur:
        out.append((start, cur))
    return out


cur = {"ids": [], "pos2id": {}, "tag": ""}


def show_formula(f, tag):
    s.remove(*cur["ids"])
    toks = tokens(f)
    widths = [46 if t in "()[]{}" else 18 * len(t) + 22 for _, t in toks]
    total = sum(widths) + 8 * (len(toks) - 1)
    x = (1280 - total) / 2
    cur["ids"], cur["pos2id"], cur["tag"] = [], {}, tag
    for (start, t), w in zip(toks, widths):
        tid = f"{tag}_{start}"
        s.box(tid, x, FY, t, sub=f"col {start + 1}" if t in "()[]{}" else None, w=w, h=62,
              style=None if t in "()[]{}" else "muted")
        cur["ids"].append(tid)
        if t in "()[]{}":
            cur["pos2id"][start] = tid
        x += w + 8


for k in range(CAP):
    s.box(f"S{k}", row_x(CAP, k, SW), SY, "", w=SW, h=70, tag=f"S[{k + 1}]")
s.label("slab", row_x(CAP, 0, SW), SY - 22, "stack S (array, capacity 8): bottom on the left", size=15, weight=700)
s.label("flab", 640, FY - 30, "", size=15, anchor="middle", weight=700)


def draw_stack(st):
    for k in range(CAP):
        if k < st.top:
            ch, at = st.S[k]
            s.set(f"S{k}", text=ch, sub=f"col {at + 1}", style="blue")
        else:
            s.set(f"S{k}", text="", sub=None, style="default")
    if st.top:
        s.pointer("top", f"S{st.top - 1}", f"top = {st.top}", side="bottom", style="active")
    else:
        s.remove("top")
    s.count(top=st.top)


show_formula(formulas[0], "f1")
s.set("flab", text=f"Formula 1 of {len(formulas)}: a loan-payment cell")
s.count(top=0)
s.step("Before a finance workbook is saved, every formula's brackets must be balanced and properly nested. "
       "Check <b>6 formulas</b>, starting with a PMT loan payment.", phase="Problem", title="Check formula brackets",
       dur=3.6, still=True)
s.step("Rule: <b>push</b> every opening bracket; a closing bracket must <b>pop</b> its partner from the top. "
       "Last opened, first closed: exactly a stack.", phase="Plan", title="Last opened, first closed", dur=3.4)

ctx = {"detail": True, "n": 0}


def hook(ev, pos, ch, st):
    ids = cur["pos2id"]
    draw_stack(st)
    if ev == "push":
        s.set(ids[pos], style="active")
        if ctx["detail"]:
            ctx["n"] += 1
            s.step(f"'{ch}' at column {pos + 1} opens a group: PUSH it. The stack now holds {st.top} open bracket"
                   f"{'s' if st.top > 1 else ''}.", phase="Formula 1", title="Scan left to right", dur=2.4,
                   still=(ctx["n"] == 2))
    elif ev == "pop":
        opener_pos = [p for p, t in ids.items() if p < pos and s.el[t]["style"] == "active"][-1]
        s.set(ids[pos], style="done"); s.set(ids[opener_pos], style="done")
        if ctx["detail"]:
            s.step(f"'{ch}' at column {pos + 1}: POP the top, '{s.el[ids[opener_pos]]['text']}' from column {opener_pos + 1}. "
                   f"They match, so this pair is closed.", dur=2.4)
    elif ev == "ok":
        s.step("End of formula and STACK-EMPTY is true: every bracket was closed in the right order. <b>Formula 1 is balanced.</b>",
               dur=2.8)
    elif ev in ("mismatch", "underflow", "unclosed"):
        if pos in ids:
            s.set(ids[pos], style="red")
        if ev == "mismatch":
            op = [p for p, tid in ids.items() if p < pos and s.el[tid]["style"] == "active"][-1]
            s.set(ids[op], style="red")
        msg = {"mismatch": f"'{ch}' at column {pos + 1} pops '{s.el[ids[op]]['text'] if ev == 'mismatch' else ''}' from column "
                           f"{op + 1 if ev == 'mismatch' else 0}: wrong partner. <b>Error</b> reported at column {pos + 1}.",
               "underflow": f"'{ch}' at column {pos + 1}, but STACK-EMPTY is true: POP would <b>underflow</b>. "
                            f"There is one closing bracket too many.",
               "unclosed": (f"End of formula but the stack is <b>not empty</b>: '{st.S[st.top - 1][0]}' from column "
                           f"{st.S[st.top - 1][1] + 1} was never closed.") if st.top else ""}[ev]
        s.step(msg, phase=ctx["phase"], title=ctx["title"], dur=3.4, still=(ev == "underflow"))


check_brackets(formulas[0], CAP, on_step=hook)

ctx["detail"] = False
for idx, (title, phase) in {3: ("Wrong partner", "Formula 4"), 4: ("Stack underflow", "Formula 5"),
                            5: ("Never closed", "Formula 6")}.items():
    s.remove("top")
    show_formula(formulas[idx], f"f{idx + 1}")
    s.set("flab", text=f"Formula {idx + 1} of {len(formulas)}")
    for k in range(CAP):
        s.set(f"S{k}", text="", sub=None, style="default")
    s.count(top=0)
    s.step(("Formulas 2 and 3 pass the same way. " if idx == 3 else "") +
           f"Formula {idx + 1}: run the same scan, starting from an empty stack.", phase=phase, title=title, dur=2.2)
    ctx["phase"], ctx["title"] = phase, title
    check_brackets(formulas[idx], CAP, on_step=hook)

# summary table
s.remove(*cur["ids"], "top", "slab", "flab", *[f"S{k}" for k in range(CAP)])
for k, f in enumerate(formulas):
    v = check_brackets(f, CAP)
    y = 100 + k * 74
    s.box(f"row{k}", 70, y, f, w=430, h=56, style="default")
    s.box(f"ver{k}", 520, y, "balanced" if v.ok else v.message, w=690, h=56, style="done" if v.ok else "red")
good = sum(check_brackets(f, CAP).ok for f in formulas)
s.count(top=0)
s.step(f"<b>{good} of {len(formulas)} formulas are balanced.</b> Each error names the exact column, so the analyst can fix it "
       f"before the workbook is saved. Every check is O(length).", phase="Done", title="Formula check report", dur=5,
       still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
