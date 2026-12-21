"""Animation trace for bucket sort, driven by the real implementation's hook.
Top row: the scores (input, later the output). Below: n = 10 buckets of width 0.1."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene, row_x  # noqa: E402
from bucket_sort import REVIEW_THRESHOLD, Stats, bucket_sort, load  # noqa: E402

apps = load(HERE.parent / "data" / "risk_scores.csv")
n = len(apps)
W, RY, RH = 100, 112, 64
BY0, BH, BGAP = 286, 50, 58
st = Stats()
state = {"drops": 0}


def eid(a):
    return f"a{a.applicant_id}"


def bx(b):
    return row_x(n, b, W)


def lay_bucket(B, b, style=None):
    for k, a in enumerate(B[b]):
        s.set(eid(a), x=bx(b), y=BY0 + k * BGAP, h=BH)
        if style:
            s.set(eid(a), style=style)


s = Scene("Bucket sort")
for b in range(n):
    s.rect(f"bk{b}", bx(b) - 4, BY0 - 34, W + 8, 4 * BGAP + 22, style="muted", label=f"{b / 10:.1f}–{(b + 1) / 10:.1f}")
s.hide(*[f"bk{b}" for b in range(n)])
for i, a in enumerate(apps):
    s.box(eid(a), row_x(n, i, W), RY, f"{a.score:.2f}", sub=a.applicant_id, w=W, h=RH)
s.step("A credit model gives 10 loan applicants a <b>probability of default</b> in [0, 1). The risk team needs them "
       "ranked lowest risk first, and scores of 0.80 or more flagged for review.",
       phase="Problem", title="Rank applicants by default risk", dur=3.8, still=True)
s.show(*[f"bk{b}" for b in range(n)])
s.step("Scores are spread fairly evenly, so split [0, 1) into <b>n = 10 equal buckets</b>. "
       "Score x goes to bucket ⌊10x⌋; on average each bucket gets about one applicant.",
       phase="Plan", title="BUCKET-SORT: n buckets of width 1/n", dur=3.6)


def hook(event, i, b, B):
    if event == "drop":
        state["drops"] += 1
        a = apps[i]
        lay_bucket(B, b)
        s.set(eid(a), style="active")
        crowd = len(B[b]) > 1
        if state["drops"] <= 5 or crowd:
            s.step(f"{a.applicant_id}: ⌊10 × {a.score:.2f}⌋ = <b>{b}</b>, so it drops into bucket {b}"
                   + (f", which now holds {len(B[b])}." if crowd else "."),
                   phase="Scatter", title="Drop each score into its bucket", dur=2.0 if crowd else 1.6)
        else:
            s.step(f"{a.applicant_id} ({a.score:.2f}) goes to bucket {b}.", dur=1.4)
        s.set(eid(a), style="default")
        if state["drops"] == n:
            s.step(f"All scores scattered in one pass: {sum(1 for x in B if x)} buckets used, at most "
                   f"{max(len(x) for x in B)} in a bucket. Only buckets with 2 or more need sorting.",
                   dur=3.0, still=True)
    elif event == "sort":
        before = i
        for a in B[b]:
            s.set(eid(a), style="active")
        moved = [a for k, a in enumerate(B[b]) if before[k] is not a]
        lay_bucket(B, b)
        s.step(f"Insertion sort bucket {b}: " +
               (f"<b>{', '.join(f'{a.score:.2f}' for a in B[b])}</b>. Small buckets make this cheap."
                if moved else "already in order."),
               phase="Sort buckets", title="Insertion sort inside each bucket", dur=3.0, still=(len(B[b]) >= 3))
        lay_bucket(B, b, "default")
    elif event == "concat":
        k = 0
        for bb in range(n):
            for a in B[bb]:
                s.set(eid(a), x=row_x(n, k, W), y=RY, h=RH, style="done")
                k += 1
        s.count(comparisons=st.comparisons, buckets=st.nonempty_buckets)
        s.step("Concatenate the buckets in order 0, 1, …, 9: the scores come out sorted.",
               phase="Gather", title="Concatenate the buckets", dur=3.0)


ranked = bucket_sort(apps, key=lambda a: a.score, stats=st, on_step=hook)
s.hide(*[f"bk{b}" for b in range(n)])
for a in ranked:
    s.set(eid(a), y=290)
    if a.score >= REVIEW_THRESHOLD:
        s.set(eid(a), style="red")
flag = [a.applicant_id for a in ranked if a.score >= REVIEW_THRESHOLD]
s.step(f"Ranked: <b>{ranked[0].applicant_id} ({ranked[0].score:.2f}) lowest risk</b> … {ranked[-1].applicant_id} "
       f"({ranked[-1].score:.2f}) highest; {' and '.join(flag)} go to manual review. Only <b>{st.comparisons} comparisons</b>: "
       f"expected Θ(n) for evenly spread scores.",
       phase="Done", title="Applicants ranked by risk", dur=4.2, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
