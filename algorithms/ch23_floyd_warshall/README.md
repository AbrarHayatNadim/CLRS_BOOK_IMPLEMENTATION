<!-- generated -->
# Floyd-Warshall: Truck travel-time matrix between warehouses (CLRS 4th ed., §23.2)

**Paradigm:** dynamic programming · ▶ **Video:** [floyd_warshall.mp4](video/floyd_warshall.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/floyd-warshall/)

## The real-world problem

A logistics firm runs trucks between **5 warehouses** in the Klang Valley (Port Klang, Shah Alam, Bangi, Nilai and the KLIA cargo hub) over 10 one-way routes. Dispatch planners need a full **travel-time matrix and the actual route** for every pair of warehouses.

![Input](docs/img/still_1.png)

## How it works

1. **Start:** D(0) = W: direct routes only; Π records the origin as predecessor of each direct route.
2. **Round k:** Allow warehouse k as an intermediate stop: d_ij = min(d_ij, d_ik + d_kj).
3. **Track routes:** When going through k is better, copy the predecessor: π_ij = π_kj.
4. **Read routes:** PRINT-ALL-PAIRS-SHORTEST-PATH follows π back from j to i.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n³) |
| Space | Θ(n²) |
| Negative edges | allowed (no negative cycle) |

A negative diagonal entry at the end reveals a negative-weight cycle. Works in place on one matrix.

**Result on the data:** Full matrix, e.g. PKG → KLIA **115 min via SA, BGI, NLI** (the direct road takes 125) and KLIA → SA **75 min via BGI**; 17 improvements over 5 rounds, no negative cycle.

## Run it

```bash
cd python && python floyd_warshall.py && python -m unittest -v test_floyd_warshall
cd java && javac FloydWarshall.java && java FloydWarshall ../data/warehouse_routes.csv
```

## Interview questions

- **Why must k be the outermost loop?** D(k) depends on D(k−1) for all pairs; the DP adds one allowed intermediate vertex per round. Putting k inside gives wrong answers.
- **Why can the update be done in place?** In round k the row and column of k do not change (d_kk = 0 without negative cycles), so overwriting entries never corrupts values still needed.
- **How do you detect a negative-weight cycle?** After the algorithm, a vertex with d_ii < 0 lies on a negative cycle.
- **How does Π let you print a route?** π_ij is the vertex before j on a shortest i → j path; recurse on (i, π_ij) and print j: O(length) per route.
- **Floyd-Warshall vs Johnson vs n × Dijkstra?** Floyd-Warshall Θ(V³) suits dense graphs; for sparse graphs Johnson's O(V E lg V) or V runs of Dijkstra (non-negative weights) are faster.

## Where it is used

- Precomputing all-pairs distance and route tables for routing and logistics planning on small, dense networks
- Transitive closure and reachability in databases and compilers (the Boolean version is Warshall's algorithm)
- Distance matrices for clustering and network analysis, e.g. closeness centrality on small graphs
