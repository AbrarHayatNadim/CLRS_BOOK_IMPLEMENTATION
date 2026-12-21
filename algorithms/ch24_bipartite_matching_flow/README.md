<!-- generated -->
# Maximum bipartite matching via flow: Assigning delivery drivers to orders (CLRS 4th ed., §24.3)

**Paradigm:** graph algorithm; reduction to maximum flow · ▶ **Video:** [bipartite_matching_flow.mp4](video/bipartite_matching_flow.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/bipartite-matching-flow/)

## The real-world problem

A courier has **5 drivers** and **5 urgent orders**. Each driver is qualified (vehicle, permits) for only some orders and can take one order per run. Assign drivers to orders to **serve as many orders as possible**.

![Input](docs/img/still_1.png)

## How it works

1. **Build G′:** Source s → every driver, driver → qualified order, every order → sink t, all capacity 1.
2. **Augment:** Each augmenting path adds one unit: one more order served.
3. **Re-route:** Reverse arcs let an assigned driver swap to another order to make room.
4. **Read off:** Driver-order edges with flow 1 form a maximum matching.

## Cost

| Measure | Value |
|---|---|
| Worst case | O(V E) |
| Augmentations | at most min(|L|, |R|) |
| One DFS | O(V + E) |

|f*| ≤ |L|, so Ford-Fulkerson does at most |L| augmentations. Hopcroft-Karp improves this to O(√V E).

**Result on the data:** Maximum matching **4 of 5 orders**: Aiman→O2, Bala→O1, Chen→O4, Devi→O3, found with 4 augmenting paths (two re-route an earlier assignment). O5 stays unserved because Bala and Eric both qualify only for O1.

## Run it

```bash
cd python && python bipartite_matching_flow.py && python -m unittest -v test_bipartite_matching_flow
cd java && javac BipartiteMatchingFlow.java && java BipartiteMatchingFlow ../data/qualified.csv
```

## Interview questions

- **Why does the flow give a valid matching?** Each driver receives at most 1 unit from s and each order sends at most 1 unit to t, so with an integral flow every driver and order is used at most once.
- **Why is the maximum flow integral?** Integrality theorem (CLRS Theorem 24.10): with integer capacities Ford-Fulkerson only ever adds integers, so it returns an integer-valued maximum flow.
- **What is the running time and why?** The flow value is at most |L|, and each augmentation is one O(V + E) search, so O(VE).
- **How can you prove that 4 is optimal here?** Bala and Eric are both qualified only for O1, so {Bala, Eric} has one neighbour: Hall's condition fails and at most 4 of 5 can be matched. Equivalently, the minimum cut has capacity 4.
- **How would you speed this up for thousands of drivers?** Use Hopcroft-Karp, which augments along a maximal set of shortest vertex-disjoint paths per phase: O(√V E).

## Where it is used

- Assigning drivers, technicians or nurses to jobs they are qualified for
- Matching students to projects or applicants to positions (without preferences)
- Scheduling: tasks to machines or time slots where each slot holds one task
