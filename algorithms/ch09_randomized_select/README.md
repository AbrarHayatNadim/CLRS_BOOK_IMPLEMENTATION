<!-- generated -->
# Randomized select: Median condo asking price (CLRS 4th ed., §9.2)

**Paradigm:** divide-and-conquer, randomized · ▶ **Video:** [randomized_select.mp4](video/randomized_select.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/randomized-select/)

## The real-world problem

A property portal reports the **median asking price** per area every night. Sorting all listings costs Θ(n lg n); we only need one rank. Here: 9 Klang Valley condo listings, find the 5th cheapest.

![Input](docs/img/still_1.png)

## How it works

1. **Random pivot:** RANDOM(p, r) picks a pivot; swap it to the end.
2. **Partition:** Smaller items go left; the pivot lands at its true rank k.
3. **Keep one side:** If i < k go left; if i > k go right looking for rank i − k.
4. **Stop:** When the pivot's rank equals i, or one item is left.

## Cost

| Measure | Value |
|---|---|
| Expected | Θ(n) |
| Worst case | Θ(n²) |
| Extra space | Θ(1) besides recursion (tail calls) |

Expected time is linear for every input; only unlucky pivot choices are slow.

**Result on the data:** Median asking price **RM 590k (Subang)**, found with **3 partitions and 14 comparisons**.

## Run it

```bash
cd python && python randomized_select.py && python -m unittest -v test_randomized_select
cd java && javac RandomizedSelect.java && java RandomizedSelect ../data/listings.csv
```

## Interview questions

- **Why is the expected time linear?** A random pivot lands in the middle half with probability 1/2, shrinking the range by at least a quarter; the expected work forms a geometric series, so it is O(n).
- **What is the worst case and when does it happen?** Θ(n²), when every pivot is the smallest or largest remaining item. With random pivots this is extremely unlikely.
- **How does it differ from quicksort?** Same partition, but it recurses into only the side that contains rank i, so the cost is n + 3n/4 + ... rather than n lg n.
- **How would you get a worst-case linear guarantee?** Use the median-of-medians pivot of SELECT (Section 9.3), or switch to it when recursion gets too deep (introselect).
- **Why a seeded generator in the code?** So runs are reproducible and Python and Java pick identical pivots; in production you would seed from a secure or time-based source.

## Where it is used

- Medians and percentiles in data analysis (e.g. NumPy partition uses introselect)
- C++ std::nth_element
- Choosing split values in k-d trees and robust statistics
