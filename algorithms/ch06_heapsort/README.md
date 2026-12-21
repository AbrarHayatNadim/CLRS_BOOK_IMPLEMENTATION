<!-- generated -->
# Heapsort: Sorting a vaccine fridge's temperature log in place (CLRS 4th ed., §6.4)

**Paradigm:** heap (selection by data structure) · ▶ **Video:** [heapsort.mp4](video/heapsort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/heapsort/)

## The real-world problem

A cold-chain data logger in a vaccine delivery van stores the last 8 hourly fridge temperatures. Before each upload it must **sort them in place** (it has almost no spare RAM) to report the minimum, median and maximum, and flag any reading outside the safe **2–8 °C** range.

![Input](docs/img/still_1.png)

## How it works

1. **Tree view:** Read the array as a complete binary tree: children of slot i are 2i+1 and 2i+2.
2. **MAX-HEAPIFY:** Let a too-small value sink, swapping with its larger child, until the subtree is a heap.
3. **BUILD-MAX-HEAP:** Heapify every internal node from the bottom up: the maximum reaches the root.
4. **Extract:** Swap the root to the end of the heap, shrink the heap, heapify the new root; repeat.

## Cost

| Measure | Value |
|---|---|
| Best case | Θ(n lg n) (distinct keys) |
| Worst case | Θ(n lg n) |
| BUILD-MAX-HEAP | O(n) |
| Extra space | Θ(1) |

In place but not stable. MAX-HEAPIFY is O(lg n) because it follows one root-to-leaf path.

**Result on the data:** Sorted 2.8, 3.1, 4.0, 4.6, 5.2, 6.4, 7.9, 8.3 °C: min 2.8, median 4.9, max 8.3, one excursion at 08:00, with **28 comparisons and 21 swaps**.

## Run it

```bash
cd python && python heapsort.py && python -m unittest -v test_heapsort
cd java && javac Heapsort.java && java Heapsort ../data/fridge_log.csv
```

## Interview questions

- **Why does BUILD-MAX-HEAP run in O(n), not O(n lg n)?** Most nodes are near the bottom: a node at height h costs O(h), and the sum over heights of n/2^(h+1) · h is O(n).
- **Why start BUILD-MAX-HEAP at slot floor(n/2) − 1 (0-based)?** Slots after it are leaves, and a single leaf is already a heap.
- **Is heapsort stable?** No: the swap of the root to the end can jump an item past equal keys.
- **Why is quicksort usually faster in practice?** Heapsort jumps around the array (poor cache locality) and does more comparisons per element; quicksort scans memory sequentially.
- **How would you find the k largest items of a stream?** Keep a min-heap of size k: each new item replaces the root if larger, O(n lg k) total.
- **What is the loop invariant of HEAPSORT?** A[0..i] is a max-heap of the i+1 smallest items, and A[i+1..n−1] holds the largest items in sorted order.

## Where it is used

- Introsort (C++ std::sort) falls back to heapsort when quicksort recurses too deep
- Sorting on embedded or memory-limited systems that need a worst-case guarantee
- The Linux kernel's lib/sort.c uses heapsort for in-kernel sorting
