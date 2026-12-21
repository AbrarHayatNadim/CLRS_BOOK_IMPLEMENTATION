<!-- generated -->
# Johnson's algorithm: Freight costs with backhaul rebates (CLRS 4th ed., §23.3)

**Paradigm:** reweighting + Bellman-Ford + Dijkstra · ▶ **Video:** [johnson.mp4](video/johnson.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/johnson/)

## The real-world problem

A freight broker prices lanes between 5 Malaysian hubs (Penang, Ipoh, Kuala Lumpur, Johor Bahru, Kuantan). Some lanes carry a **backhaul rebate** larger than the trip cost, so their net cost is **negative**. The broker needs the **cheapest net cost between every pair** of hubs.

![Input](docs/img/still_1.png)

## How it works

1. **Add s:** A new vertex s with a 0-cost edge to every vertex.
2. **Bellman-Ford:** h(v) = δ(s, v); stops if a negative cycle exists.
3. **Reweight:** w′(u, v) = w + h(u) − h(v) ≥ 0; every u → v path shifts by the same h(u) − h(v).
4. **Dijkstra × V:** Run Dijkstra from each u on w′, then D[u][v] = d′(u, v) − h(u) + h(v).

## Cost

| Measure | Value |
|---|---|
| Binary heap | O(VE lg V) |
| Fibonacci heap | O(V² lg V + VE) |
| Bellman-Ford part | O(VE) |
| Space | Θ(V²) output |

Handles negative edges; detects negative cycles. Better than Floyd-Warshall's Θ(V³) when E is much smaller than V².

**Result on the data:** Potentials h = PEN 0, IPH −4, KL −3, JB 0, KTN 0; all reweighted lanes ≥ 0; best deal **JB → KL → IPH nets −4** (RM 400 back); Penang is unreachable from every other hub.

## Run it

```bash
cd python && python johnson.py && python -m unittest -v test_johnson
cd java && javac Johnson.java && java Johnson ../data/freight_lanes.csv
```

## Interview questions

- **Why does reweighting keep shortest paths?** Any u → v path's new weight is its old weight + h(u) − h(v): a constant for the pair, so the order of paths does not change.
- **Why is w′ non-negative?** h(v) = δ(s, v) satisfies the triangle inequality h(v) ≤ h(u) + w(u, v), so w + h(u) − h(v) ≥ 0.
- **Why add a new vertex s instead of starting Bellman-Ford at some hub?** s reaches every vertex with 0-weight edges, so every h(v) is finite, and since no edge enters s it creates no new cycles.
- **Why not just add a constant to every edge to make it non-negative?** That penalises paths with many edges more than paths with few, so shortest paths change.
- **When is Floyd-Warshall the better choice?** On dense graphs (E close to V²) Johnson costs about V³ lg V, worse than Floyd-Warshall's simple Θ(V³).

## Where it is used

- All-pairs shortest paths on large sparse graphs with some negative weights, e.g. cost networks with credits or rebates
- The same potential (reweighting) trick makes min-cost-flow algorithms (successive shortest paths) use Dijkstra on residual graphs with negative reduced costs
- Precomputing distance tables for sparse road or transport networks in routing tools
