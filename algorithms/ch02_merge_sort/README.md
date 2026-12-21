# Merge sort: reconciling bank transactions (CLRS 4th ed., §2.3)

**Paradigm:** divide and conquer · **Running time:** Θ(n lg n) in every case · **Extra space:** Θ(n) · **Stable:** yes

▶ **Video:** [merge_sort_bank_transactions.mp4](video/merge_sort_bank_transactions.mp4) (1:40) · **Interactive version:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/merge-sort/)

## The real-world problem

Three bank branches (A, B, C) send the day's card transactions to head office as they arrive. Network delays mean the combined feed is **out of order**. To reconcile the day, the ledger needs every transaction in **time order**. When two transactions have the same timestamp, they must keep their **arrival order**, because auditors replay the ledger exactly.

| Arrival order | T1 10:05 | T2 09:12 | T3 11:30 | T4 08:47 | T5 11:30 | T6 09:58 | T7 08:15 | T8 10:42 |
|---|---|---|---|---|---|---|---|---|
| **Ledger order** | T7 08:15 | T4 08:47 | T2 09:12 | T6 09:58 | T1 10:05 | T8 10:42 | T3 11:30 | T5 11:30 |

Merge sort fits well:
- **Stable.** On a tie, MERGE takes from the left half first, so T3 stays ahead of T5.
- **Predictable.** Θ(n lg n) even for adversarial input, unlike quicksort's worst case.
- **Scales past memory.** Banks merge sorted files from branches or days; the merge step is exactly what external sorting does on disk.
- **Free audit metric.** While merging, it counts **inversions**: pairs that arrived out of order (CLRS Problem 2-4). This feed has 15 of a possible 28.

![Problem](docs/img/problem.png)

## How it works

1. **Divide:** split A[p..r] at q = ⌊(p + r)/2⌋.
2. **Conquer:** sort each half recursively. A single element is already sorted (base case p ≥ r).
3. **Combine:** MERGE the two sorted halves. Compare only the **front** of each half, move the smaller one to the output, and repeat. When one half is empty, copy the rest.

![Divide](docs/img/divide.png)
![Compare](docs/img/compare.png)
![Tie](docs/img/tie.png)

## Analysis

T(n) = 2T(n/2) + Θ(n). The recursion tree has lg n + 1 levels and each level does Θ(n) merging work, so T(n) = Θ(n lg n).

| n | Merge sort ≈ n lg n comparisons | Insertion sort ≈ n²/4 (random input) |
|---|---|---|
| 8 (this example) | 17 actual | 15 shifts here (= inversions) |
| 1,000 | ≈ 10,000 | ≈ 250,000 |
| 1,000,000 | ≈ 20 million | ≈ 250 billion |

For this tiny, nearly balanced example insertion sort does comparable work. The gap opens as n grows.

## Run it

```bash
# Python 3.9+
cd python && python merge_sort.py && python -m unittest -v test_merge_sort

# Java 17+
cd java && javac MergeSort.java MergeSortTest.java && java MergeSort ../data/transactions.csv && java MergeSortTest
```

Both print the ledger, **17 comparisons** and **15 inversions**. The tests check edge cases, random arrays against the built-in sort, inversion counts against brute force, stability, and the bank feed.

## Files

| File | What it is |
|---|---|
| `python/merge_sort.py` | MERGE-SORT and MERGE with key function, stability, comparison and inversion counting |
| `java/MergeSort.java` | The same in Java, generic over any `Comparator` |
| `data/transactions.csv` | The 8-transaction branch feed |
| `video/animation.html` | Animation source; open in a browser to play, pause and seek |
| `video/merge_sort_bank_transactions.mp4` | Rendered video, 1280×720, 30 fps |

## Interview questions this answers

- *Why is merge sort stable?* MERGE uses `<=`, taking the left element on ties.
- *Why Θ(n) extra space?* MERGE copies both halves into L and R.
- *How do you count inversions in O(n lg n)?* When R[j] is taken while L still has `len(L) − i` items, each forms an inversion with R[j].
- *Why not quicksort here?* Quicksort isn't stable and has a Θ(n²) worst case; merge sort guarantees Θ(n lg n) and order on ties.
