<!-- generated -->
# Approximate TSP tour (metric): A delivery van's round trip (CLRS 4th ed., §35.2.1)

**Paradigm:** approximation; graphs · ▶ **Video:** [approx_tsp.mp4](video/approx_tsp.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/approx-tsp/)

## The real-world problem

A pharmacy wholesaler's van leaves its Petaling Jaya hub, must call once at each of **7 clinics and pharmacies** in the Klang Valley, and return. The exact travelling-salesperson problem is NP-hard, so we build a tour from a **minimum spanning tree** that is guaranteed to be at most **twice** the shortest round trip.

![Input](docs/img/still_1.png)

## How it works

1. **MST:** MST-PRIM from the depot: c(T) ≤ c(H*), since deleting a leg of the best tour leaves a spanning tree.
2. **Full walk:** Walking around T crosses every tree edge twice: cost 2·c(T).
3. **Preorder:** List stops in preorder, i.e. the full walk with repeat visits skipped.
4. **Shortcut:** By the triangle inequality, skipping never adds length: c(H) ≤ 2·c(T) ≤ 2·c(H*).

## Cost

| Measure | Value |
|---|---|
| Time | Θ(V²) on a complete graph (array MST-PRIM) |
| Approximation ratio | 2 (metric costs) |
| Exact (brute force) | Θ(V!) |

Without the triangle inequality no polynomial-time constant-factor approximation exists unless P = NP (Theorem 35.3).

**Result on the data:** MST 55.2 km. Preorder tour DEP → KLS → KPG → SBH → CHR → PCH → KLG → SRD → DEP = **101.2 km**. Brute-force optimum **72.0 km**. Ratio **1.41 ≤ 2**.

## Run it

```bash
cd python && python approx_tsp.py && python -m unittest -v test_approx_tsp
cd java && javac ApproxTsp.java && java ApproxTsp ../data/delivery_stops.csv
```

## Interview questions

- **Why is c(T) ≤ c(H*)?** Removing any one edge from an optimal tour leaves a Hamiltonian path, which is a spanning tree; the MST weighs no more than any spanning tree, and costs are nonnegative.
- **Where exactly is the triangle inequality used?** When the preorder list skips vertices the full walk revisits: the direct edge u → w is no longer than the path u → … → w it replaces, so c(H) ≤ c(W) = 2c(T).
- **What happens without the triangle inequality?** Theorem 35.3: if P ≠ NP, no polynomial-time algorithm achieves any constant ratio ρ for general TSP, because such an algorithm would decide Hamiltonian cycle.
- **How does Christofides improve the ratio to 3/2?** Instead of doubling the whole tree, it adds a minimum-weight perfect matching on the odd-degree vertices of the MST, takes an Euler tour and shortcuts it. The matching costs at most half the optimum.
- **Is the factor 2 tight for this algorithm?** Essentially yes: there are metric instances where the preorder tour approaches twice the optimum. On this data the ratio is 1.41, driven by the 18 km jump SBH → CHR.
- **What is the running time?** Dominated by the MST: Θ(V²) with the array version of Prim on a complete graph, which is optimal for dense input; the preorder walk is Θ(V).

## Where it is used

- First-cut routes for delivery, courier and field-service vehicles before local improvement (2-opt)
- Ordering drill holes or plotter strokes in PCB and CNC manufacturing
- A starting tour for heuristic TSP solvers; Christofides' algorithm refines the same MST idea to a 3/2 ratio
