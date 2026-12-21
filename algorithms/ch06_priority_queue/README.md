<!-- generated -->
# Priority queue (binary max-heap): Emergency department triage queue (CLRS 4th ed., §6.5)

**Paradigm:** data structure (heap) · ▶ **Video:** [priority_queue.mp4](video/priority_queue.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/priority-queue/)

## The real-world problem

An emergency department gives each arriving patient an **urgency score**. Whenever a doctor is free, the most urgent waiting patient must be seen next, and a patient who deteriorates must be moved up at once. A max-priority queue does each of these in **O(lg n)**.

![Input](docs/img/still_1.png)

## How it works

1. **Insert:** Put the newcomer in the next free slot and let it bubble up past smaller parents.
2. **Extract-max:** Take the root, move the last item to the root and let it sink (MAX-HEAPIFY).
3. **Increase-key:** Raise the key, then bubble up; a handle map finds the item in O(1).
4. **One path:** Each operation walks one root-to-leaf path: O(lg n) steps.

## Cost

| Measure | Value |
|---|---|
| MAXIMUM | Θ(1) |
| INSERT | O(lg n) |
| EXTRACT-MAX | O(lg n) |
| INCREASE-KEY | O(lg n) |

Space Θ(n). Building a queue from n items at once takes O(n) with BUILD-MAX-HEAP.

**Result on the data:** Served **P5 (90), P3 (85), P2 (75), P4 (60)** in that order; P6 (55), P1 (40) and P7 (35) still waiting, with 18 comparisons and 9 swaps.

## Run it

```bash
cd python && python priority_queue.py && python -m unittest -v test_priority_queue
cd java && javac PriorityQueueHeap.java && java PriorityQueueHeap ../data/er_triage.csv
```

## Interview questions

- **Why not just keep the waiting list sorted?** Inserting into a sorted array costs O(n) shifts; a heap does it in O(lg n).
- **Why does MAX-HEAP-INSERT start the key at −∞?** So it can reuse INCREASE-KEY: a −∞ leaf never breaks the heap, and raising it bubbles it to the right place.
- **How do you find a patient for INCREASE-KEY quickly?** Store a handle: a map from object to its current slot, updated on every swap.
- **What breaks if two patients have the same urgency?** Nothing, but their order is arbitrary; add arrival time as a tie-breaker for fairness (first come, first served).
- **How would you support DECREASE-KEY or DELETE?** Decrease: set the key and MAX-HEAPIFY down. Delete: move the last item into the slot, then bubble up or sift down as needed.
- **Which algorithms need a min-priority queue?** Dijkstra's shortest paths, Prim's minimum spanning tree and Huffman coding.

## Where it is used

- Operating-system and job schedulers that run the highest-priority ready task
- Dijkstra's and Prim's algorithms (as a min-priority queue)
- Event-driven simulation: always process the next event in time
