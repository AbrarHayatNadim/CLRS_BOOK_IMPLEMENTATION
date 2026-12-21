<!-- generated -->
# Kruskal's algorithm: Laying fibre between district towns at least cost (CLRS 4th ed., §21.2)

**Paradigm:** greedy · ▶ **Video:** [kruskal.mp4](video/kruskal.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/kruskal/)

## The real-world problem

A telecom operator wants to connect 8 district towns around Dhaka (Dhaka, Gazipur, Narayanganj, Narsingdi, Munshiganj, Manikganj, Tangail, Kishoreganj) with fibre-optic cable. There are 13 possible trench routes. Choose routes so that **every town is connected** and the **total trench length is as small as possible**.

![Input](docs/img/still_1.png)

## How it works

1. **MAKE-SET:** Every town starts in its own set.
2. **Sort:** Sort the candidate edges by length.
3. **FIND-SET:** Take the next edge if its ends are in different sets.
4. **UNION:** Merge the two sets; stop caring once V − 1 edges are chosen.

## Cost

| Measure | Value |
|---|---|
| Time | O(E lg V) |
| Sorting | O(E lg E) = O(E lg V) |
| Disjoint-set work | O(E α(V)) |

With union by rank and path compression the set operations are almost linear; sorting dominates. If edges arrive already sorted, Kruskal is O(E α(V)).

**Result on the data:** Fibre links: **DHK–NGJ 20, NGJ–MSG 25, DHK–GZP 35, NSD–NGJ 45, DHK–MNK 60, NSD–KSG 60, GZP–TGL 70**. Total **315 km** (7 links) instead of 685 km for all 13 routes.

## Run it

```bash
cd python && python kruskal.py && python -m unittest -v test_kruskal
cd java && javac Kruskal.java && java Kruskal ../data/fibre_routes.csv
```

## Interview questions

- **Why is the greedy choice safe?** When Kruskal takes edge (u, v), u and v lie in different trees. Take the cut between u's tree and the rest: (u, v) is a light edge crossing it, and no edge of A crosses it, so by CLRS Theorem 21.1 (cut property) A plus (u, v) is still contained in some MST.
- **What is the running time and what dominates?** Sorting costs O(E lg E) = O(E lg V) because E < V². The V MAKE-SETs and 2E FIND-SETs and V − 1 UNIONs cost O(E α(V)) with union by rank and path compression, so sorting dominates.
- **Is the MST unique?** If all edge weights are distinct, yes. With ties there may be several MSTs with the same total weight; here DHK–MNK and NSD–KSG both have 60 km, but both are needed, so the tree is still unique.
- **Kruskal or Prim?** Kruskal suits sparse graphs given as edge lists and gives the minimum spanning forest of a disconnected graph for free. Prim with a Fibonacci heap is O(E + V lg V), better for dense graphs; with a binary heap both are O(E lg V).
- **How would you get k clusters out of this?** Stop after V − k unions (or remove the k − 1 longest MST edges). That is single-linkage clustering: it maximises the minimum distance between clusters.
- **What changes if the cost is per link rather than per km?** Every edge then has the same weight and any spanning tree is minimum; the interesting version is then a degree- or diameter-constrained tree, which is NP-hard in general.

## Where it is used

- Designing least-cost cable, pipe and road networks (the classic Borůvka problem of electrifying Moravia)
- Single-linkage clustering: stop Kruskal at k components
- Approximation algorithms, e.g. the 2-approximation for metric TSP built on an MST
