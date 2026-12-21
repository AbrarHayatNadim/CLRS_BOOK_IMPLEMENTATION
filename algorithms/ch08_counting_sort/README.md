<!-- generated -->
# Counting sort: Ordering loan applications by risk grade (CLRS 4th ed., §8.2)

**Paradigm:** non-comparison sorting (counting) · ▶ **Video:** [counting_sort.mp4](video/counting_sort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/counting-sort/)

## The real-world problem

A bank's credit team receives loan applications graded from **0 (lowest risk) to 5**. They work best grade first, and applications with the same grade must stay in **arrival order** for fairness. With only 6 possible keys, counting sort does this in Θ(n + k).

![Input](docs/img/still_1.png)

## How it works

1. **Count:** C[g] = number of applications with grade g.
2. **Add up:** Running sums: C[g] = number with grade ≤ g, the last slot grade g may use.
3. **Place:** Scan A from the back: put A[j] at B[C[key]] and decrease C[key].
4. **Stable:** Back-to-front placement keeps equal keys in their original order.

## Cost

| Measure | Value |
|---|---|
| All cases | Θ(n + k) |
| Extra space | Θ(n + k) |
| Comparisons | none |

Linear when k = O(n). Not in place. Beats the Ω(n lg n) comparison-sort bound because it never compares keys.

**Result on the data:** Grade counts [1, 3, 2, 2, 1, 1]; work order **L05, L02, L04, L09, L06, L10, L01, L07, L03, L08**, equal grades in arrival order.

## Run it

```bash
cd python && python counting_sort.py && python -m unittest -v test_counting_sort
cd java && javac CountingSort.java && java CountingSort ../data/loan_queue.csv
```

## Interview questions

- **How can counting sort beat the Ω(n lg n) lower bound?** The bound applies to comparison sorts; counting sort uses keys as array indices and never compares them.
- **Why is the last loop run from n down to 1?** Items are placed from the right end of each key's block, so the last equal item goes rightmost: that keeps the sort stable.
- **When is counting sort a bad idea?** When the key range k is much larger than n (e.g. 64-bit IDs): Θ(n + k) time and space explode.
- **Is it in place?** No: it needs the output array B (Θ(n)) and the count array C (Θ(k)).
- **What changes for keys in a range a..b?** Subtract a from every key, so k = b − a.
- **Why does radix sort need stability from its digit sort?** Later passes must not undo the order produced by earlier, less significant digits.

## Where it is used

- The stable per-digit pass inside radix sort
- Histograms and bucketing of small integer codes (grades, ratings, ages, status codes)
- Ranking candidates by integer score, e.g. exam marks out of 100
