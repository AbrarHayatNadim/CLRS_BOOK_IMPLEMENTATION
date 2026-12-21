<!-- generated -->
# Insertion sort: Ranking a trader's watch list (CLRS 4th ed., §2.1)

**Paradigm:** incremental · ▶ **Video:** [insertion_sort.mp4](video/insertion_sort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/insertion-sort/)

## The real-world problem

A trader's screen shows 7 Bursa Malaysia stocks. After each price update the list must be re-ranked by **today's % change, best first**. The list is short and usually almost in order, exactly where insertion sort shines.

![Input](docs/img/still_1.png)

## How it works

1. **Pick:** Take the next item as the **key**.
2. **Compare and shift:** Shift larger-ranked items in the prefix one place right.
3. **Insert:** Drop the key into the gap. The prefix grows by one.

## Cost

| Measure | Value |
|---|---|
| Best case | Θ(n) |
| Average case | Θ(n²) |
| Worst case | Θ(n²) |
| Extra space | Θ(1) |

Stable and in place. Number of shifts = number of inversions.

**Result on the data:** Ranked AXIATA +2.6%, TENAGA +1.9%, CIMB +1.2%, MAYBANK +0.8%, IHH +0.3%, PCHEM −0.4%, GENTING −1.5% with **14 comparisons and 10 shifts**.

## Run it

```bash
cd python && python insertion_sort.py && python -m unittest -v test_insertion_sort
cd java && javac InsertionSort.java && java InsertionSort ../data/watchlist.csv
```

## Interview questions

- **Why is insertion sort Θ(n) on sorted input?** Each key stops after one comparison, so the inner loop never shifts: n − 1 comparisons in total.
- **What does the number of shifts measure?** The number of inversions: pairs that are out of order. Each shift fixes exactly one.
- **Is it stable?** Yes: the inner loop stops at an equal key, so equal items never pass each other.
- **Why do TimSort and introsort use it?** For small arrays its low overhead beats the n lg n algorithms in practice.

## Where it is used

- Re-ranking small, nearly sorted lists (leaderboards, watch lists)
- The small-array base case inside TimSort and introsort
- Online sorting as items arrive one by one
