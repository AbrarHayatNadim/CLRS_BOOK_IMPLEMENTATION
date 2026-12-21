<!-- generated -->
# Breadth-first search: Fewest hops across KL rail interchanges (CLRS 4th ed., §20.2)

**Paradigm:** graph traversal · ▶ **Video:** [bfs.mp4](video/bfs.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/bfs/)

## The real-world problem

A commuter at **KL Sentral** wants the route with the **fewest hops** to any interchange station on a simplified Kuala Lumpur rail map (Kelana Jaya, Ampang, Kajang, Putrajaya and Monorail lines). Every hop counts the same, so the fewest-hop route is a shortest path in an unweighted graph.

![Input](docs/img/still_1.png)

## How it works

1. **Start:** Give the source distance 0 and put it in the queue.
2. **Dequeue:** Take the station at the front: it is the nearest unfinished one.
3. **Discover:** Each unseen neighbour gets distance d + 1, parent u, and joins the back of the queue.
4. **PRINT-PATH:** Follow parent links back from the target to the source.

## Cost

| Measure | Value |
|---|---|
| Time | O(V + E) |
| Extra space | O(V) |
| PRINT-PATH | O(path length) |

Each vertex is enqueued at most once and each adjacency list is scanned once. Distances are shortest-path distances in an unweighted graph (CLRS Theorem 20.5).

**Result on the data:** From KL Sentral: **1 hop** to PSN, HT; **2** to MJ, BB, CSL; **3** to TTW, KLCC, TRX. Routes: **SEN → PSN → MJ → TTW** and **SEN → PSN → BB → TRX** (3 hops each).

## Run it

```bash
cd python && python bfs.py && python -m unittest -v test_bfs
cd java && javac BreadthFirstSearch.java && java BreadthFirstSearch ../data/kl_rail.csv
```

## Interview questions

- **Why does BFS find shortest paths in an unweighted graph?** The queue holds vertices in non-decreasing order of d, with at most two distinct values (k and k + 1). So a vertex is discovered first along a path with the fewest edges, and d[v] equals the true distance (CLRS Lemma 20.3 and Theorem 20.5).
- **Why is BFS O(V + E) and not O(V²)?** With adjacency lists each vertex is enqueued and dequeued once, and each list is scanned once when its vertex is dequeued, so the total scan is the sum of degrees, Θ(E). With an adjacency matrix it would be Θ(V²).
- **What breaks if the edges have different weights?** BFS still minimises the number of edges, not the total weight. Use Dijkstra for non-negative weights, or 0-1 BFS with a deque when weights are only 0 or 1.
- **How would you get fewest line changes instead of fewest stations?** Change the graph, not the algorithm: make a vertex per (station, line), with weight-0 edges along a line and weight-1 edges for a change, then run 0-1 BFS (or BFS on a graph whose edges are whole rides on one line).
- **Does the BFS tree depend on adjacency order?** The distances do not, but which parent a vertex gets (and so which of several equal-length routes PRINT-PATH prints) does. That is why both implementations scan neighbours in the file's order.
- **How do you make BFS scale to a huge social graph?** Bidirectional BFS from both ends meets in the middle and explores about 2·b^(k/2) instead of b^k vertices; frontier-based parallel BFS is used in graph engines.

## Where it is used

- Fewest-transfer or fewest-hop routing in transit and computer networks
- Degrees of separation in social networks (people you may know)
- Web crawlers and peer-to-peer broadcast that expand level by level
