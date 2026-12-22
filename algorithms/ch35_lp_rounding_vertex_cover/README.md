<!-- generated -->
# Weighted vertex cover by LP rounding: Cheapest monitoring stations for a pipe network (CLRS 4th ed., §35.4)

**Paradigm:** approximation; linear programming · ▶ **Video:** [lp_rounding_vertex_cover.mp4](video/lp_rounding_vertex_cover.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/lp-rounding-vertex-cover/)

## The real-world problem

A water utility must monitor all **10 pipe segments** of a district network. A station at a junction watches every segment that meets there, but station costs differ from RM 4k at the pump station to RM 15k at the treatment plant. Choose junctions so every segment is watched at the **lowest total cost**: the NP-hard **minimum-weight vertex cover**.

![Input](docs/img/still_1.png)

## How it works

1. **Relax:** Replace x(v) ∈ {0, 1} by 0 ≤ x(v) ≤ 1, keeping x(u) + x(v) ≥ 1 for every edge.
2. **Solve:** Run SIMPLEX (here on the dual edge-pricing LP, in exact fractions) to get an optimal x̄.
3. **Round:** C = {v : x̄(v) ≥ ½}: every edge has an endpoint at ½ or more, so C is a cover.
4. **Bound:** w(C) ≤ Σ 2·w(v)·x̄(v) = 2·z*_LP ≤ 2·w(C*).

## Cost

| Measure | Value |
|---|---|
| LP solve | polynomial (ellipsoid or interior point); simplex is fast in practice |
| Rounding | O(V) |
| Approximation ratio | 2 |
| Exact (brute force) | O(2^V · E) |

Basic optimal solutions of this LP are half-integral (every x̄ is 0, ½ or 1), which the tests check against an enumeration of {0, ½, 1}^V.

**Result on the data:** LP optimum **30.5** after 8 simplex pivots: x̄ = TPL ½, HOS ½, MKT ½, PMP 1, SCH 0, IND 0, RSV ½. Rounded cover TPL, HOS, MKT, PMP, RSV costs **RM 57k**. Brute-force optimum TPL, MKT, PMP costs **RM 31k**. Ratio **1.84 ≤ 2**.

## Run it

```bash
cd python && python lp_rounding_vertex_cover.py && python -m unittest -v test_lp_rounding_vertex_cover
cd java && javac LpRoundingVertexCover.java && java LpRoundingVertexCover ../data/junctions.csv ../data/pipe_segments.csv
```

## Interview questions

- **Why is the rounded set a vertex cover?** Every edge satisfies x̄(u) + x̄(v) ≥ 1, so at least one endpoint has x̄ ≥ ½ and is kept.
- **Prove the factor 2.** The LP optimum z* is at most the cost of the best cover, since any cover is a feasible 0-1 solution. For each kept v, w(v) ≤ 2w(v)x̄(v), so w(C) ≤ 2Σ w(v)x̄(v) = 2z* ≤ 2w(C*).
- **How did you solve the LP without a library?** With positive weights the bounds x ≤ 1 never bind, so I solve the dual 'edge pricing' LP, max Σy(e) subject to the prices at each vertex summing to at most w(v), with CLRS SIMPLEX and Bland's rule in exact fractions. Its all-zero start is feasible, and the primal x̄ is read from the slack coefficients of the final objective (CLRS 29.91).
- **Why are the LP values only 0, ½ or 1?** Every vertex (basic solution) of the vertex-cover polytope is half-integral (Nemhauser and Trotter). Odd cycles such as the triangle TPL–HOS–MKT are what force halves; on bipartite graphs the LP is integral by König's theorem.
- **What does the dual mean here?** Each pipe segment is charged a price; a junction's segments may pay at most its station cost. Any cover must pay for every priced segment at some endpoint, so total price is a lower bound: the primal-dual view behind 2-approximations that need no LP solver at all.
- **Can rounding with a threshold other than ½ help?** Not in the worst case: thresholds above ½ can leave edges uncovered, and below ½ keep more vertices. Improving on 2 would beat the best known bound for vertex cover.

## Where it is used

- Placing monitoring or inspection equipment with site-dependent costs on networks (pipelines, roads, links)
- The LP-relaxation and rounding pattern used across operations research for set cover, facility location and scheduling
- Lower bounds from the LP prune the search tree in branch-and-bound solvers for exact vertex cover
