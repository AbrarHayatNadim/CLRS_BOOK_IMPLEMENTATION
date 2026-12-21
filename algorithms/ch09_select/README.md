<!-- generated -->
# Deterministic linear-time select: p95 API latency with a guarantee (CLRS 4th ed., §9.3)

**Paradigm:** divide-and-conquer · ▶ **Video:** [select_linear.mp4](video/select_linear.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/select-linear/)

## The real-world problem

A payment gateway's SLO says **95% of requests finish under 500 ms**. The monitor must compute the p95 of each window in bounded time, even on adversarial data. Here: 20 requests, find the 19th fastest.

![Input](docs/img/still_1.png)

## How it works

1. **Peel:** While the size is not a multiple of 5, remove the minimum.
2. **Groups of 5:** Sort each strided group; the medians fill the middle fifth.
3. **Median of medians:** Recursively SELECT the median of those medians as pivot x.
4. **Partition and recurse:** Partition around x and recurse into the side holding rank i.

## Cost

| Measure | Value |
|---|---|
| Worst case | Θ(n) |
| Recurrence | T(n) ≤ T(n/5) + T(7n/10) + O(n) |
| Extra space | O(lg n) recursion |

Since 1/5 + 7/10 < 1, the work shrinks geometrically. Constants are larger than randomized select.

**Result on the data:** p95 latency **410 ms** (request R14), under the 500 ms objective, with **106 comparisons in 7 SELECT calls**.

## Run it

```bash
cd python && python select_linear.py && python -m unittest -v test_select_linear
cd java && javac Select.java && java Select ../data/latency.csv
```

## Interview questions

- **Why groups of 5 and not 3?** With groups of 3 the recurrence is T(n/3) + T(2n/3) + O(n), whose parts sum to n, giving Θ(n lg n). Groups of 5 (or 7) make the parts sum to less than n.
- **How many items are guaranteed on each side of the pivot?** At least half the groups have 3 items ≤ x, so roughly 3n/10 items are ≤ x, and symmetrically ≥ x. Each recursive call is on at most about 7n/10 items.
- **Why does the 4th edition peel off minimums first?** So that n is a multiple of 5 and the groups are exact; each peel costs a linear scan but happens at most 4 times per call.
- **Is SELECT used in practice?** Mostly as a fallback: introselect starts with fast random or median-of-3 pivots and switches to median of medians if progress stalls.
- **How does it compare with sorting for one percentile?** Sorting is Θ(n lg n); SELECT is Θ(n) worst case. For many percentiles at once, sorting once can be simpler.

## Where it is used

- Worst-case guarantees inside introselect (e.g. C++ std::nth_element implementations)
- Pivot selection for a worst-case O(n lg n) quicksort
- Percentiles and medians in systems that must bound latency
