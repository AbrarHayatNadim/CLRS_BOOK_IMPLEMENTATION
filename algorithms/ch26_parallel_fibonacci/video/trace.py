"""Animation trace for P-FIB: the computation DAG is built from the real recorded run (hook), then its
work and critical path are shown, a greedy 2-processor schedule is replayed, and the benchmark table printed."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from parallel_fibonacci import (Dag, bounds, build, greedy_schedule, p_fib, span, span_path,  # noqa: E402
                                work)

cfg = json.loads((HERE.parent / "data" / "job.json").read_text())
N, P = cfg["demo_n"], cfg["demo_processors"]
X0, DX, Y0, DY = 64, 72, 150, 100
SUB = {"spawn": "spawn", "call": "call", "sync": "sync", "leaf": "base"}
ESTYLE = {"spawn": "blue", "call": "default", "cont": "muted", "return": "muted"}

s = Scene("Parallel Fibonacci (P-FIB)")
code = ["P-FIB(n)", "  if n ≤ 1: return n", "  x = spawn P-FIB(n − 1)", "  y = P-FIB(n − 2)", "  sync", "  return x + y"]
for k, line in enumerate(code):
    s.label(f"code{k}", 110 if k == 0 else 140, 175 + 42 * k, line.strip(), size=24 if k == 0 else 21, weight=800 if k == 0 else 600,
            style="blue" if k in (2, 4) else None)
s.rect("qbox", 640, 140, 560, 290, style="blue", label="Capacity question")
q = ["How many cores should we rent", "for a fork-join job?", "Measure work T1 and span Tinf,", "then predict T_P for P = 1 ... 1024."]
for k, line in enumerate(q):
    s.label(f"q{k}", 920, 215 + 48 * k, line, size=22, anchor="middle", weight=700 if k < 2 else 500)
s.step("A risk team will port a recursive pricing routine to a fork-join framework. Before renting cores they "
       "benchmark CLRS's <b>P-FIB</b>: the <i>spawn</i>ed call may run in parallel with the next line until <i>sync</i>.",
       phase="Problem", title="How many cores can a fork-join job use?", dur=4.0, still=True)
s.hide(*[f"code{k}" for k in range(len(code))], *[f"q{k}" for k in range(len(q))], "qbox")

s.label("lg1", 64, 560, "blue arrow: spawn", size=14, style="blue", weight=700)
s.label("lg2", 240, 560, "dark arrow: call", size=14, weight=700)
s.label("lg3", 400, 560, "grey arrow: continuation or return", size=14, style="muted", weight=700)
dag = Dag()
done_inst = {"n": 0}


def node_xy(st):
    return X0 + DX * st.id, Y0 + DY * st.depth


def hook(event, st):
    x, y = node_xy(st)
    s.node(f"v{st.id}", x, y, str(st.n), sub=SUB[st.kind], r=22, style="chosen")
    for u, v, kind in dag.edges:                                  # edges recorded so far
        eid = f"e{u}_{v}"
        if eid not in s.el:
            s.edge(eid, f"v{u}", f"v{v}", directed=True, style=ESTYLE[kind])
    s.count(strands=len(dag.strands))
    if st.kind == "spawn" and st.depth == 0:
        s.step(f"Run P-FIB({N}) once and record it. Its first strand (A) tests n and <b>spawns</b> P-FIB({N - 1}); "
               "each strand is one unit of work.", phase="Record DAG", title=f"Record the computation DAG of P-FIB({N})",
               dur=2.8)
    elif st.kind == "sync":
        done_inst["n"] += 1
        cap = (f"P-FIB({st.n}) completes: its spawned child and its called child both <b>return</b> into the sync "
               "strand, which adds x + y.")
        if st.depth == 0:
            cap = (f"The whole DAG: {len(dag.strands)} strands. Children sit between their parent's spawn, call and sync "
                   "strands; edges only point rightwards in time.")
        s.step(cap, dur=2.6 if st.depth else 3.0, still=False)
    for k in range(len(dag.strands)):
        s.set(f"v{k}", style="default")


value, _, _ = p_fib(N, dag, on_step=hook)
t1, path = work(dag), span_path(dag)
tinf = len(path)
for k in range(t1):
    s.set(f"v{k}", style="blue")
s.counters = {}
s.count(work=t1)
s.step(f"<b>Work</b> T1 = number of strands = <b>{t1}</b>: the time one core needs (CLRS formula 4F(n+1) − 3 "
       f"= 4·5 − 3).", phase="Work and span", title="Work T1 and span Tinf", dur=3.0)
on = set(path)
for k in range(t1):
    s.set(f"v{k}", style="red" if k in on else "muted")
for u, v, kind in dag.edges:
    s.set(f"e{u}_{v}", style="red" if (u in on and v in on and path.index(v) == path.index(u) + 1) else "muted")
s.count(work=t1, span=tinf, parallelism=f"{t1 / tinf:.3f}")
s.step(f"<b>Span</b> Tinf = longest path = <b>{tinf}</b> strands (red): even infinitely many cores need {tinf} steps. "
       f"Parallelism T1/Tinf = {t1 / tinf:.3f}: on average about 2 strands can run at once.",
       still=True, dur=4.0)
for u, v, kind in dag.edges:
    s.set(f"e{u}_{v}", style=ESTYLE[kind])

steps = greedy_schedule(dag, P)
lo, hi = bounds(t1, tinf, P)
indeg = {k: 0 for k in range(t1)}
for u, v, _ in dag.edges:
    indeg[v] += 1
finished = set()
for k in range(t1):
    s.set(f"v{k}", style="default")
s.counters = {}
s.count(step=0, busy=0, idle=0)
s.step(f"Now a <b>greedy scheduler on {P} cores</b>: at every step it runs up to {P} <i>ready</i> strands (all "
       "predecessors done), never idling a core when work is ready.", phase=f"Greedy, P = {P}",
       title=f"Greedy schedule on {P} cores", dur=3.2)
busy = idle = 0
for t, run in enumerate(steps):
    for v in run:
        finished.add(v)
    busy += len(run)
    idle += P - len(run)
    for k in range(t1):
        s.set(f"v{k}", style="active" if k in run else ("done" if k in finished else "default"))
    s.count(step=t + 1, busy=busy, idle=idle)
    names = " and ".join(f"P-FIB({dag.strands[v].n}) {SUB[dag.strands[v].kind]}" for v in run)
    if len(run) == P:
        cap = f"Step {t + 1}: a <b>complete step</b>, both cores busy (orange): {names}. Green strands are finished."
    else:
        cap = f"Step {t + 1}: only one strand is ready, an <b>incomplete step</b>: one core idles ({names})."
    s.step(cap, dur=1.3, still=(t == 4))
s.step(f"Greedy finishes in <b>T_{P} = {len(steps)}</b> steps: inside the bounds max(⌈T1/P⌉, Tinf) = {lo} and "
       f"⌊T1/P⌋ + Tinf = {hi}. The {idle} idle slots come from the narrow parts of the DAG.", dur=3.6)

# Benchmark table
s.hide(*[f"v{k}" for k in range(t1)], *[f"e{u}_{v}" for u, v, _ in dag.edges], "lg1", "lg2", "lg3")
bn = cfg["bench_n"]
bval, bdag = build(bn)
b1, binf = work(bdag), span(bdag)
procs = cfg["processors"]
W = 120
s.counters = {}
s.count(work=b1, span=binf, parallelism=f"{b1 / binf:.1f}")
rows = [("cores P", 190), ("time T_P", 270), ("bound", 350), ("speedup", 430)]
for name, y in rows:
    s.label(f"rl{y}", 40, y + 38, name, size=16, weight=800, style="muted")
for i, p in enumerate(procs):
    tp = len(greedy_schedule(bdag, p))
    blo, bhi = bounds(b1, binf, p)
    x = row_x(len(procs), i, W, gap=10, x0=140)
    sp = b1 / tp
    good = sp >= 0.9 * p
    s.box(f"p{i}", x, 190, str(p), w=W, h=60, style="blue")
    s.box(f"t{i}", x, 270, f"{tp:,}", w=W, h=60)
    s.box(f"b{i}", x, 350, f"≤ {bhi:,}", w=W, h=60, style="muted")
    s.box(f"s{i}", x, 430, f"{sp:.2f}×", w=W, h=60, style="done" if good else "red")
s.label("note", 640, 540, f"P-FIB({bn}): work {b1:,}, span {binf}, parallelism ≈ {b1 // binf}; bound = ⌊T1/P⌋ + Tinf", size=18,
        anchor="middle", weight=700)
s.step(f"Benchmark P-FIB({bn}): speedup stays almost linear up to 64 cores (green) but only <b>608×</b> on 1024 cores, "
       f"because P approaches the parallelism ≈ {b1 // binf}. Rent cores well below T1/Tinf.",
       phase="Done", title="Speedup on 1 to 1024 cores", dur=5.0, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
