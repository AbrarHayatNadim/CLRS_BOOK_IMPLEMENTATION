"""k-means clustering with Lloyd's procedure (CLRS 4th ed., Section 33.1) applied to a real problem:
segmenting a bank's credit-card customers by monthly spending (groceries & bills vs travel & dining).

Lloyd's procedure alternates two steps until no point changes cluster:
  assign: put every point in the cluster of its nearest center (squared Euclidean distance),
  update: move every center to the mean (centroid) of its cluster.
Neither step can increase the objective f = sum of squared distances to the assigned center, so f is
non-increasing and the procedure stops after finitely many iterations (at a local optimum).

Deterministic choices (so Python and Java give identical runs):
  * initial centers = the first k points of the input, in file order;
  * ties in distance go to the lower-numbered center;
  * a center whose cluster becomes empty stays where it is.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

Point = Tuple[float, float]


def sqdist(p: Point, q: Point) -> float:
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    return dx * dx + dy * dy


@dataclass
class Result:
    centers: List[Point]
    assign: List[int]
    iterations: int
    objective: float
    history: List[float] = field(default_factory=list)   # objective after each assignment step


def objective(points: List[Point], centers: List[Point], assign: List[int]) -> float:
    f = 0.0
    for p, a in zip(points, assign):
        f += sqdist(p, centers[a])
    return f


def k_means(points: List[Point], k: int, max_iter: int = 100, on_step: Optional[Callable] = None) -> Result:
    """Lloyd's procedure. on_step(event, info): "init", "assign", "update" with centers/assign/objective."""
    if not 1 <= k <= len(points):
        raise ValueError("need 1 <= k <= number of points")
    centers = [points[i] for i in range(k)]             # deterministic initialisation: first k points
    assign = [-1] * len(points)
    history: List[float] = []
    if on_step:
        on_step("init", {"centers": centers[:], "assign": assign[:]})
    it = 0
    while it < max_iter:
        it += 1
        changed = 0
        for i, p in enumerate(points):                  # assignment step
            best, bd = 0, sqdist(p, centers[0])
            for c in range(1, k):
                d = sqdist(p, centers[c])
                if d < bd:                              # strict: ties go to the lower-numbered center
                    best, bd = c, d
            if assign[i] != best:
                assign[i] = best
                changed += 1
        f = objective(points, centers, assign)
        history.append(f)
        if on_step:
            on_step("assign", {"it": it, "centers": centers[:], "assign": assign[:], "changed": changed, "f": f})
        if changed == 0:                                # no point moved: converged
            break
        for c in range(k):                              # update step: centroid of each cluster
            sx = sy = 0.0
            cnt = 0
            for p, a in zip(points, assign):
                if a == c:
                    sx += p[0]
                    sy += p[1]
                    cnt += 1
            if cnt:
                centers[c] = (sx / cnt, sy / cnt)
        if on_step:
            on_step("update", {"it": it, "centers": centers[:], "assign": assign[:],
                               "f": objective(points, centers, assign)})
    return Result(centers, assign, it, objective(points, centers, assign), history)


def load(path: Path) -> Tuple[List[str], List[Point]]:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    return [r["customer"] for r in rows], [(float(r["groceries_bills_rm_k"]), float(r["travel_dining_rm_k"]))
                                           for r in rows]


def main() -> None:
    names, pts = load(Path(__file__).resolve().parents[1] / "data" / "customers.csv")
    r = k_means(pts, 3)
    print(f"iterations: {r.iterations}")
    print("objective by iteration: " + " ".join(f"{v:.4f}" for v in r.history))
    for c, (x, y) in enumerate(r.centers):
        members = [n for n, a in zip(names, r.assign) if a == c]
        print(f"cluster {c + 1}: center ({x:.4f}, {y:.4f})  size {len(members)}  " + " ".join(members))
    print(f"final objective: {r.objective:.4f}")


if __name__ == "__main__":
    main()
