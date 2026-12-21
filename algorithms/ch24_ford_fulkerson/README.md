<!-- generated -->
# Ford-Fulkerson method: Maximum daily throughput of a supply network (CLRS 4th ed., §24.2)

**Paradigm:** graph algorithm; network flow (augmenting paths) · ▶ **Video:** [ford_fulkerson.mp4](video/ford_fulkerson.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/ford-fulkerson/)

## The real-world problem

A factory in **Penang** ships finished goods to the **Johor port** through hubs in Ipoh, Kuantan, Kuala Lumpur and Seremban. Each of the 9 one-way road links can carry a limited number of truckloads a day. What is the **maximum number of truckloads per day** that can reach the port, and which roads limit it?

![Input](docs/img/still_1.png)

## How it works

1. **Residual network:** Spare room c − f on each road, plus a reverse arc for every truckload that could be cancelled.
2. **Find a path:** Depth-first search from the source for any path to the sink with spare room.
3. **Augment:** Push the bottleneck amount c_f(p): add on forward roads, subtract on reverse arcs.
4. **Stop:** No path left means the flow is maximum; the reachable set is a minimum cut.

## Cost

| Measure | Value |
|---|---|
| Integer capacities (DFS paths) | O(E |f*|) |
| One path search | O(V + E) |
| Edmonds-Karp (BFS paths) | O(V E²) |

|f*| is the maximum-flow value. With irrational capacities the basic method may not terminate; choosing shortest paths (Edmonds-Karp) fixes the bound.

**Result on the data:** Maximum throughput **16 truckloads/day** after 6 augmenting paths (one cancels flow on KL→SER). The minimum cut {PEN, IPH, KUA} has capacity IPH→KL 7 + KUA→JB 6 + KUA→SER 3 = **16**.

## Run it

```bash
cd python && python ford_fulkerson.py && python -m unittest -v test_ford_fulkerson
cd java && javac FordFulkerson.java && java FordFulkerson ../data/supply_network.csv
```

## Interview questions

- **Why does a plain greedy 'push along any path' fail without reverse arcs?** An early path can block better ones. Reverse arcs in the residual network let later paths cancel that flow, so the method is never stuck in a bad choice.
- **State the max-flow min-cut theorem.** These are equivalent: f is a maximum flow; the residual network has no augmenting path; |f| = c(S, T) for some cut. So the largest flow equals the smallest cut capacity (CLRS Theorem 24.6).
- **What is the running time?** With integer capacities each augmentation adds at least 1, so at most |f*| iterations of an O(V + E) search: O(E |f*|). This can be huge when capacities are large.
- **How do you recover the minimum cut?** After the last search, S = vertices reachable from s in G_f. Every edge from S to V − S is saturated and every edge back carries 0, so c(S, T) = |f|.
- **Why does CLRS forbid antiparallel edges?** So each residual arc corresponds to exactly one edge of G. If both (u, v) and (v, u) exist, split one with a new vertex; the max flow does not change.
- **What does integrality give you?** With integer capacities the method returns an integer maximum flow, which is why flow can solve matching problems exactly.

## Where it is used

- Throughput planning in supply-chain, rail and pipeline networks
- Bipartite matching and assignment (drivers to jobs, workers to shifts)
- Image segmentation with graph cuts in computer vision
