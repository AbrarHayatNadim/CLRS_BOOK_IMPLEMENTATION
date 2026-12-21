<!-- generated -->
# Prim's algorithm: Planning power lines from a substation (CLRS 4th ed., §21.2)

**Paradigm:** greedy · ▶ **Video:** [prim.mp4](video/prim.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/prim/)

## The real-world problem

A utility planner must connect 8 towns in Negeri Sembilan (Seremban, Nilai, Port Dickson, Rembau, Tampin, Kuala Pilah, Bahau, Kuala Klawang) to the grid, growing the network outward from the **Seremban substation**. There are 14 possible line routes. Find the set of lines that connects every town with the **least total length**.

![Input](docs/img/still_1.png)

## How it works

1. **Initialise:** Every key is ∞ except the root's 0; all vertices go into the min-priority queue.
2. **Extract:** EXTRACT-MIN gives the vertex with the cheapest edge into the tree; that edge joins the MST.
3. **Relax keys:** For each neighbour still in Q, a lighter edge lowers its key with DECREASE-KEY.
4. **Repeat:** Until Q is empty; the pi pointers form the tree.

## Cost

| Measure | Value |
|---|---|
| Binary heap | O(E lg V) |
| Fibonacci heap | O(E + V lg V) |
| Array (no heap) | O(V²) |

V EXTRACT-MINs and up to E DECREASE-KEYs. The plain array version is best for dense graphs.

**Result on the data:** Power lines: **SBN–NLI 25, SBN–RBU 28, RBU–TPN 22, SBN–PD 32, TPN–KPH 33, KPH–BHU 30, SBN–KKL 40**. Total **210 km** with 7 lines.

## Run it

```bash
cd python && python prim.py && python -m unittest -v test_prim
cd java && javac Prim.java && java Prim ../data/power_lines.csv
```

## Interview questions

- **Why is the edge chosen by EXTRACT-MIN safe?** The tree A built so far defines a cut (vertices in the tree versus those still in Q). u's key is the lightest edge crossing that cut, and no edge of A crosses it, so by the cut property (CLRS Theorem 21.1) adding it keeps A inside some MST.
- **Walk through the running time with a binary heap.** Building Q is O(V); there are V EXTRACT-MINs at O(lg V) each and at most E DECREASE-KEYs at O(lg V) each, so O((V + E) lg V) = O(E lg V) for a connected graph.
- **How does Prim differ from Dijkstra?** The code is almost identical, but Prim's key is the weight of the single edge into the tree, while Dijkstra's key is the total distance from the source. Prim minimises total tree weight; Dijkstra minimises each path length.
- **Why does DECREASE-KEY need a position index?** To find v inside the heap in O(1) before sifting it up. Without the index you would search the heap in O(V). Libraries such as Python's heapq lack DECREASE-KEY, so people push duplicates and skip stale entries ('lazy deletion'), which costs O(E lg E) = O(E lg V).
- **When would you choose Prim over Kruskal?** On dense graphs (use the O(V²) array version), when the graph is given as adjacency lists or implicitly, or when you want a tree grown from a specific source. Kruskal is simpler on sparse edge lists.
- **Is a minimum spanning tree also a shortest-path tree from the substation?** No. Here Kuala Pilah is 33 + 22 + 28 = 83 km from Seremban along the MST, though a direct 38 km line exists. Minimising total length and minimising each town's distance to the source are different objectives.

## Where it is used

- Designing least-cost electricity, water and gas distribution networks grown from a source
- Network design in telecoms and approximate Steiner trees
- Generating random mazes (randomised Prim) and image segmentation on pixel graphs
