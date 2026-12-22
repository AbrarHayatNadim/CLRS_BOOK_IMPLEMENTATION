<!-- generated -->
# Approximate vertex cover: Placing security cameras in a mall (CLRS 4th ed., §35.1)

**Paradigm:** approximation; graphs · ▶ **Video:** [approx_vertex_cover.mp4](video/approx_vertex_cover.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/approx-vertex-cover/)

## The real-world problem

A shopping mall's security team must watch **10 corridors** joining 8 junctions (entrance, atrium, food court, cinema, ATM lobby...). A camera at a junction sees every corridor that ends there. Finding the **fewest cameras** is the NP-hard minimum vertex cover problem, so we accept a fast answer that is provably within **2×** of the best.

![Input](docs/img/still_1.png)

## How it works

1. **Pick:** Take any edge (u, v) still in E' (here: the first in file order).
2. **Cover both:** Add u and v to C: one of them must be in any cover, we just do not know which.
3. **Discard:** Delete from E' every edge incident on u or v; they are now covered.
4. **Bound:** Picked edges form a matching, so |C| = 2·|matching| ≤ 2·|C*|.

## Cost

| Measure | Value |
|---|---|
| Time | O(V + E) |
| Approximation ratio | 2 |
| Exact (brute force) | O(2^V · E) |

Theorem 35.1. The bound is tight: on a single edge, or a perfect matching, the algorithm takes both ends of every edge. O(V + E) uses adjacency lists; this short version rescans the edge list each round (O(V·E), fine for a floor plan).

**Result on the data:** Corridors picked: ATR–ENT, FDC–WC, PRK–ATM, giving **6 cameras** (ATM, ATR, ENT, FDC, PRK, WC). Brute-force optimum: **4 cameras** (ATM, CIN, ENT, FDC). Ratio **6/4 = 1.50 ≤ 2**.

## Run it

```bash
cd python && python approx_vertex_cover.py && python -m unittest -v test_approx_vertex_cover
cd java && javac ApproxVertexCover.java && java ApproxVertexCover ../data/mall_corridors.csv
```

## Interview questions

- **Why is the result at most twice the optimum?** The picked edges share no endpoint, so they form a matching A. Any cover contains at least one endpoint of each edge of A, so |C*| ≥ |A|, while the algorithm returns exactly 2|A| vertices.
- **Is the factor 2 tight for this algorithm?** Yes. On a graph that is a perfect matching (for example one edge), it takes both ends of every edge while the optimum takes one.
- **Why not just pick the vertex of highest degree each time?** That greedy heuristic has no constant guarantee: there are graphs where it is Θ(lg V) times the optimum.
- **Can we do better than 2 in polynomial time?** No algorithm with ratio 2 − ε for a constant ε > 0 is known, and under the Unique Games Conjecture none exists. The best known algorithms achieve 2 − o(1).
- **How does vertex cover relate to independent set?** C is a vertex cover exactly when V − C is an independent set, so the optimum problems are equivalent, but the 2-approximation does not carry over to independent set.
- **What changes if junctions have different camera costs?** Use the weighted version: solve the LP relaxation and take every vertex with x ≥ 1/2, which is also a 2-approximation (APPROX-MIN-WEIGHT-VC, Section 35.4).

## Where it is used

- Placing monitors or sensors so every link of a communication network is observed
- Choosing a small set of proteins or genes that touches every interaction in a conflict graph (removing conflicts in sequence data)
- A building block in kernelisation and branch-and-bound solvers for exact vertex cover
