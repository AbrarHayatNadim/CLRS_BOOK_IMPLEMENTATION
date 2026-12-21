<!-- generated -->
# Edmonds-Karp algorithm: Maximum replication throughput between data centres (CLRS 4th ed., §24.2)

**Paradigm:** graph algorithm; network flow (shortest augmenting paths) · ▶ **Video:** [edmonds_karp.mp4](video/edmonds_karp.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/edmonds-karp/)

## The real-world problem

A bank replicates data from its **Cyberjaya** data centre to a backup site in **Johor** over 11 leased one-way fibre links, each with a capacity in Gbit/s. What is the **maximum replication throughput**, and which links form the bottleneck?

![Input](docs/img/still_1.png)

## How it works

1. **BFS in G_f:** Find a path with the fewest links among arcs that still have spare capacity.
2. **Augment:** Push the bottleneck c_f(p); subtract on reverse arcs to cancel earlier flow.
3. **Distances grow:** The BFS distance to every site never decreases, so each link is critical O(V) times.
4. **Stop and cut:** When BFS cannot reach the sink, the reached set S is a minimum cut.

## Cost

| Measure | Value |
|---|---|
| Worst case | O(V E²) |
| Augmentations | O(V E) |
| One BFS | O(V + E) |

Independent of the capacity values, unlike basic Ford-Fulkerson's O(E |f*|). Push-relabel methods achieve O(V³) and better.

**Result on the data:** Maximum throughput **8 Gbit/s** after 4 shortest paths of 3, 3, 4 and 6 links (the last cancels 1 Gbit/s on KL→SRB). Minimum cut S = {CYB, PTJ, SRB, MLK}: **CYB→KL 3 + MLK→JHB 5 = 8**.

## Run it

```bash
cd python && python edmonds_karp.py && python -m unittest -v test_edmonds_karp
cd java && javac EdmondsKarp.java && java EdmondsKarp ../data/fibre_links.csv
```

## Interview questions

- **What changes from Ford-Fulkerson?** Only the path choice: each augmenting path is a shortest path (fewest edges) in the residual network, found by BFS.
- **Why are there only O(VE) augmentations?** BFS distances δ_f(s, v) never decrease (Lemma 24.7). Each augmentation saturates a critical edge (u, v); before it can be critical again, the distance to u must grow by at least 2, so each edge is critical at most |V|/2 times.
- **Why can basic Ford-Fulkerson be slow?** With large capacities a bad path choice can add only 1 unit per iteration, giving |f*| iterations (CLRS Figure 24.7); with irrational capacities it may not even terminate.
- **How do you get the minimum cut?** Run one more BFS in the final residual network; the reached set S and the edges leaving it form a minimum cut, all saturated.
- **What is faster in practice?** Dinic's algorithm (blocking flows on BFS levels, O(V²E)) and push-relabel (CLRS 3rd ed. Ch. 26, O(V³) with relabel-to-front) are common in practice.

## Where it is used

- Capacity planning for data, telecom and transport networks
- Bipartite matching and scheduling reductions (with unit capacities it behaves like Hopcroft-Karp's ideas)
- Graph-cut image segmentation and project selection via minimum cuts
