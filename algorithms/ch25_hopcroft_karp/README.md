<!-- generated -->
# Hopcroft-Karp algorithm: Placing students in project slots (CLRS 4th ed., §25.1)

**Paradigm:** graph algorithm; augmenting paths in phases · ▶ **Video:** [hopcroft_karp.mp4](video/hopcroft_karp.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/hopcroft-karp/)

## The real-world problem

Six final-year students applied to supervised project slots (fraud-detection ML, credit risk, payments blockchain and others); each slot takes one student. Place **as many students as possible** in slots they applied for, fast enough to scale to a whole faculty.

![Input](docs/img/still_1.png)

## How it works

1. **BFS layers:** From all free students, alternate unmatched edges (L→R) and matched edges (R→L) until a free slot appears.
2. **DFS in Hᵀ:** From each free slot in the last layer, walk back one layer at a time, deleting visited vertices.
3. **Flip:** M = M ⊕ (P₁ ∪ … ∪ P_k): every path adds one matched edge.
4. **Repeat:** The shortest path length grows every phase, so there are O(√V) phases.

## Cost

| Measure | Value |
|---|---|
| Worst case | O(E √V) |
| One phase | O(E) |
| Phases | O(√V) |

After √V phases, augmenting paths are longer than √V, so at most √V more augmentations (and phases) remain.

**Result on the data:** All **6 of 6 students placed** in **3 phases** (3, 2 and 1 paths of lengths 1, 3 and 5): Aisyah→P2, Boon→P4, Chandra→P3, Daniel→P6, Farah→P1, Hafiz→P5.

## Run it

```bash
cd python && python hopcroft_karp.py && python -m unittest -v test_hopcroft_karp
cd java && javac HopcroftKarp.java && java HopcroftKarp ../data/applications.csv
```

## Interview questions

- **Why must the paths in one phase be vertex-disjoint?** Then flipping them together is the same as flipping them one by one: each stays an augmenting path, so |M| grows by the number of paths.
- **Why only O(√V) phases?** The shortest augmenting path length strictly increases each phase. After √V phases it exceeds √V; the symmetric difference with a maximum matching has disjoint augmenting paths of that length, so at most about √V more remain, each needing at most one phase.
- **What is the difference between maximal and maximum here?** The set of paths in a phase is maximal (no other shortest path avoids them), not necessarily the largest such set; that is enough for the bound and takes only O(E).
- **How does it compare with matching via Ford-Fulkerson?** Ford-Fulkerson augments one path at a time: O(VE). Hopcroft-Karp batches shortest paths: O(E√V).
- **How do you find the paths in O(E)?** BFS builds the layered dag H from the free L vertices; DFS in Hᵀ from free R vertices in the last layer walks back layer by layer, and every vertex visited is deleted, so each edge is examined O(1) times.

## Where it is used

- Large-scale assignment: students to projects, applicants to interview slots
- Subroutine in other algorithms, e.g. minimum vertex cover in bipartite graphs (König) and some scheduling problems
- Task-to-machine and request-to-server assignment where each server takes one task
