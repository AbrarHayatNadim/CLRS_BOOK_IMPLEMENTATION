<!-- generated -->
# Parallel merge sort (P-MERGE-SORT): Time-ordering a payment gateway's logs on many cores (CLRS 4th ed., §26.3)

**Paradigm:** parallel divide-and-conquer · ▶ **Video:** [parallel_merge_sort.mp4](video/parallel_merge_sort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/parallel-merge-sort/)

## The real-world problem

Two servers of a payment gateway write their log events out of order. Before fraud checks can replay a payment's history, the events must be sorted by time on a multi-core machine. Plain parallel merge sort still merges serially (span Θ(n)); **P-MERGE-SORT** also splits each merge into independent pieces.

![Input](docs/img/still_1.png)

## How it works

1. **Divide:** Spawn P-MERGE-SORT on the left half, call it on the right half, sync.
2. **Median:** Take x, the median of the longer sorted run.
3. **Split point:** Binary search finds where x belongs in the shorter run; x's final slot is known.
4. **Recurse:** Merge the parts below x and above x in parallel, then copy B back with a parallel for.

## Cost

| Measure | Value |
|---|---|
| Work | Θ(n lg n) |
| Span of P-MERGE | Θ(lg² n) |
| Span of P-MERGE-SORT | Θ(lg³ n) |
| Parallelism | Θ(n / lg² n) |

Each recursive merge gets at most 3/4 of the elements, so P-MERGE has Θ(lg n) levels, each with a Θ(lg n) binary search. Uses Θ(n) extra space; not stable.

**Result on the data:** Time order 87 S2 auth, 143 S2 risk, 230 S2 3DS, 371 S1 3DS, 412 S1 auth, 506 S2 capture, 655 S1 capture, 918 S1 settle: **work 138, span 40**, parallelism 3.45. For 16,384 events: work 1,194,890, span **849**, parallelism ≈ 1407.

## Run it

```bash
cd python && python parallel_merge_sort.py && python -m unittest -v test_parallel_merge_sort
cd java && javac ParallelMergeSort.java && java ParallelMergeSort ../data/gateway_events.csv
```

## Interview questions

- **Why is naive parallel merge sort limited?** Its serial merge has span Θ(n), so Tinf(n) = Tinf(n/2) + Θ(n) = Θ(n) and parallelism is only Θ(lg n).
- **Why take the median of the longer run?** It guarantees that each recursive merge gets at most 3/4 of the elements, so the recursion depth is O(lg n).
- **What is the span of P-MERGE?** PM∞(n) = PM∞(3n/4) + Θ(lg n) = Θ(lg² n): Θ(lg n) levels, each with a Θ(lg n) binary search.
- **And of P-MERGE-SORT?** PMS∞(n) = PMS∞(n/2) + Θ(lg² n) = Θ(lg³ n).
- **Is P-MERGE stable?** No: swapping the runs so the longer comes first can reorder equal keys. A stable variant breaks ties by original position.
- **Why coarsen in practice?** Spawning tiny tasks costs more than it saves; real implementations switch to a serial sort below a few thousand elements.

## Where it is used

- Parallel sorting in multicore libraries (e.g. GNU libstdc++ parallel mode, Intel oneTBB / Cilk sort samples)
- Java's Arrays.parallelSort, which uses a parallel sort-merge with ForkJoinPool
- Sorting and merging time-stamped logs, trades and events before replay or analysis
