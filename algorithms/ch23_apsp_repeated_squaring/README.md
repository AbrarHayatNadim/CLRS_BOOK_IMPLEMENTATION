<!-- generated -->
# APSP by repeated squaring: Travel-time table between Klang Valley towns (CLRS 4th ed., §23.1)

**Paradigm:** dynamic programming (min-plus matrix products) · ▶ **Video:** [apsp_repeated_squaring.mp4](video/apsp_repeated_squaring.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/apsp-repeated-squaring/)

## The real-world problem

A commuter app needs the **fastest peak-hour travel time between every pair** of 5 Klang Valley towns (Kuala Lumpur, Petaling Jaya, Shah Alam, Klang, Putrajaya). Only 9 direct roads are known, and times differ by direction because of rush-hour traffic. Fill in the whole 5 × 5 table.

![Input](docs/img/still_1.png)

## How it works

1. **Start:** L(1) = W: 0 on the diagonal, road minutes for direct roads, ∞ elsewhere.
2. **Extend:** EXTEND-SHORTEST-PATHS: L'[i][j] = min over k of L[i][k] + W[k][j], a matrix product with (min, +) in place of (+, ×).
3. **Slow:** SLOW-APSP extends n − 2 times to reach L(n − 1).
4. **Square:** FASTER-APSP computes L(2), L(4), L(8), …: only ⌈lg(n − 1)⌉ products.

## Cost

| Measure | Value |
|---|---|
| EXTEND-SHORTEST-PATHS | Θ(n³) |
| SLOW-APSP | Θ(n⁴) |
| FASTER-APSP | Θ(n³ lg n) |
| Extra space | Θ(n²) |

Assumes no negative-weight cycle. Floyd-Warshall (Θ(n³)) is faster; this method matters because it is matrix multiplication in disguise.

**Result on the data:** Fastest times for all pairs, e.g. KL → KLG **53 min** and the longest, KLG → PTJ **99 min**; FASTER-APSP needed **2 products (250 min-plus steps)** vs SLOW-APSP's 3 (375), and both agree.

## Run it

```bash
cd python && python apsp_repeated_squaring.py && python -m unittest -v test_apsp_repeated_squaring
cd java && javac ApspRepeatedSquaring.java && java ApspRepeatedSquaring ../data/travel_minutes.csv
```

## Interview questions

- **Why is it correct to stop at L(n − 1)?** With no negative cycle, some shortest path is simple and has at most n − 1 edges, so L(r) = L(n − 1) for every r ≥ n − 1; overshooting with squaring is harmless.
- **Why may FASTER-APSP square L instead of multiplying by W?** The min-plus product is associative, so L(2r) = L(r) · L(r): a best path of at most 2r edges splits into two halves of at most r edges each.
- **What is the analogy with ordinary matrix multiplication?** Replace + by min and × by +: ∞ plays the role of 0 and 0 plays the role of 1.
- **Can this detect a negative-weight cycle?** Yes: compute one more product; if any diagonal entry becomes negative, or L(2m) differs from L(m) for m ≥ n − 1, there is a negative cycle.
- **Why not use Strassen's algorithm to speed this up?** Strassen needs subtraction, an additive inverse, and min has none; min-plus products are not known to be truly subcubic in general.
- **When would you choose Floyd-Warshall instead?** Almost always for dense graphs: Θ(n³) with tiny constants; Johnson's algorithm for sparse graphs.

## Where it is used

- Distance tables between all pairs of locations in route-planning and logistics tools
- Min-plus (tropical) matrix products in graph libraries and GPU graph analytics, where shortest paths are written as matrix algebra (e.g. the GraphBLAS standard)
- Counting and bounding shortest paths by number of hops, e.g. routes with at most r transfers
