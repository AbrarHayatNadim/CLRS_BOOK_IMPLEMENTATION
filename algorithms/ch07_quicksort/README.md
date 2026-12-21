<!-- generated -->
# Quicksort: Sort a shop page by price (CLRS 4th ed., §7.1)

**Paradigm:** divide-and-conquer · ▶ **Video:** [quicksort.mp4](video/quicksort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/quicksort/)

## The real-world problem

An online shop shows 8 phone accessories. When a shopper taps **Sort by price: low to high**, the server must reorder the page's array quickly and **in place**. Quicksort is the classic in-memory choice: fast on average, with tiny extra memory.

![Input](docs/img/still_1.png)

## How it works

1. **Pivot:** Take the last item, x = A[r], as the pivot.
2. **Partition:** Scan with j; each item ≤ x is swapped into the growing low side A[p..i].
3. **Place:** Swap the pivot into slot i+1: it is now in its final position.
4. **Recurse:** Quicksort the low side and the high side; no merge step is needed.

## Cost

| Measure | Value |
|---|---|
| Best case | Θ(n lg n) |
| Average case | Θ(n lg n) |
| Worst case | Θ(n²) |
| Extra space | O(n) stack worst case, O(lg n) if recursing on the smaller side first |

In place, not stable. PARTITION is Θ(n) on a subarray of n items.

**Result on the data:** Sorted USB-C cable RM19, Phone case RM35, Charger RM49, Car mount RM65, Ring light RM79, Power bank RM89, Earbuds RM129, Smartwatch RM159 with **14 comparisons in 5 partitions** (13 exchanges).

## Run it

```bash
cd python && python quicksort.py && python -m unittest -v test_quicksort
cd java && javac Quicksort.java && java Quicksort ../data/products.csv
```

## Interview questions

- **When does Lomuto quicksort hit Θ(n²)?** When every partition is lopsided, e.g. already sorted input or all keys equal: n(n−1)/2 comparisons.
- **Why is it fast in practice despite the worst case?** The inner loop is tiny and scans memory sequentially, and any constant-fraction split (even 9-to-1) still gives O(n lg n).
- **How do you avoid the worst case?** Pick a random pivot (randomized quicksort), use median-of-three, or switch to heapsort when recursion is too deep (introsort).
- **What is PARTITION's loop invariant?** A[p..i] ≤ x, A[i+1..j−1] > x, and A[r] = x; when j reaches r the pivot is swapped to i+1.
- **Is quicksort stable? In place?** In place (O(lg n) stack with care) but not stable: long-distance swaps can reorder equal keys.
- **Lomuto vs Hoare partition?** Hoare's scans from both ends, does about three times fewer swaps on average and handles equal keys better; Lomuto is simpler to prove correct.

## Where it is used

- Standard library sorts: C's qsort and Java's Arrays.sort for primitives (dual-pivot quicksort)
- Introsort (C++ std::sort): quicksort with a heapsort fallback
- Quickselect for medians and percentiles uses the same PARTITION
