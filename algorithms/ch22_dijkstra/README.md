<!-- generated -->
# Dijkstra's algorithm: Fastest delivery routes from a parcel hub (CLRS 4th ed., §22.3)

**Paradigm:** greedy · ▶ **Video:** [dijkstra.mp4](video/dijkstra.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/dijkstra/)

## The real-world problem

A courier firm dispatches vans from its hub in **Shah Alam** to six drop-off areas in the Klang Valley (Subang Jaya, Puchong, Petaling Jaya, Bangsar, KL city centre, Cheras) over 10 two-way roads with typical driving minutes. Find the **fastest route from the hub to every area**.

![Input](docs/img/still_1.png)

## How it works

1. **Initialise:** d(hub) = 0, every other d = ∞; all places go into a min-priority queue.
2. **Extract:** EXTRACT-MIN gives the closest unsettled place; its d is now final.
3. **Relax:** For each road out of it, RELAX; a shorter time lowers the key with DECREASE-KEY.
4. **Repeat:** Until the queue is empty; the π pointers form a shortest-path tree.

## Cost

| Measure | Value |
|---|---|
| Binary heap | O((V + E) lg V) |
| Fibonacci heap | O(V lg V + E) |
| Array (no heap) | O(V²) |

Requires non-negative edge weights. V EXTRACT-MINs and at most E DECREASE-KEYs.

**Result on the data:** Fastest minutes from the hub: SJ 12, PC 20, PJ 22, BS 31, KLC 39, CH 51. The Cheras van goes **SA → SJ → PJ → BS → KLC → CH in 51 min**, beating the Puchong route (53 min).

## Run it

```bash
cd python && python dijkstra.py && python -m unittest -v test_dijkstra
cd java && javac Dijkstra.java && java Dijkstra ../data/roads.csv
```

## Interview questions

- **Why is d(u) final when u is extracted?** Suppose a shorter path to u existed. It leaves the settled set S at some edge (x, y) with y still in Q; y.d ≤ that path's prefix ≤ the path < u.d because weights are non-negative, so y would have been extracted before u. Contradiction (CLRS Theorem 22.6).
- **Where does the running time come from?** V INSERTs and V EXTRACT-MINs plus at most E DECREASE-KEYs, each O(lg V) with a binary heap: O((V + E) lg V). A Fibonacci heap makes DECREASE-KEY O(1) amortised, giving O(V lg V + E).
- **What goes wrong with a negative edge?** A settled vertex could later be reached more cheaply through the negative edge, but Dijkstra never revisits it, so its d can be wrong. Bellman-Ford handles that case.
- **How do you implement it with Python's heapq, which has no DECREASE-KEY?** Push a new (d, v) entry on every improvement and skip entries whose d is stale when popped (lazy deletion). It costs O(E lg E) = O(E lg V).
- **How does Dijkstra differ from Prim?** Same skeleton, different key: Prim's key is the single edge weight into the tree, Dijkstra's key is the total distance from the source.
- **How would a real routing app speed this up?** Stop when the destination is extracted, search from both ends, add a heuristic (A*), or precompute shortcuts (contraction hierarchies), and update weights with live traffic.

## Where it is used

- Route planning in navigation and delivery apps (often with A* or contraction hierarchies on top)
- Link-state network routing such as OSPF and IS-IS
- Shortest paths in game maps, robotics and logistics networks
