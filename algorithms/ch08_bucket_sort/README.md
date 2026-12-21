<!-- generated -->
# Bucket sort: Ranking loan applicants by default risk (CLRS 4th ed., §8.4)

**Paradigm:** distribution sorting · ▶ **Video:** [bucket_sort.mp4](video/bucket_sort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/bucket-sort/)

## The real-world problem

A lender's credit model gives each applicant a **probability of default** between 0 and 1. The scores are spread fairly evenly, and the risk team needs them ranked lowest risk first, with scores of **0.80 or more** flagged for manual review. Bucket sort exploits the even spread to sort in expected linear time.

![Input](docs/img/still_1.png)

## How it works

1. **Scatter:** Put score x into bucket ⌊n·x⌋ of n equal-width buckets.
2. **Sort:** Insertion-sort each bucket; with even data buckets are tiny.
3. **Gather:** Concatenate buckets 0, 1, …, n−1: the result is sorted.
4. **The catch:** If many scores crowd into one bucket, that bucket's insertion sort is Θ(n²).

## Cost

| Measure | Value |
|---|---|
| Expected (uniform input) | Θ(n) |
| Worst case | Θ(n²) |
| Extra space | Θ(n) |

Expected time is Θ(n) whenever the sum of squared bucket sizes is linear in expectation. Stable if items are appended and insertion sort is used.

**Result on the data:** Ranked A02 0.07, A07 0.14, A04 0.31, A09 0.33, A05 0.36, A08 0.55, A01 0.58, A10 0.71, A03 0.83, A06 0.92; **A03 and A06 flagged** for review; 7 buckets used, only 4 comparisons.

## Run it

```bash
cd python && python bucket_sort.py && python -m unittest -v test_bucket_sort
cd java && javac BucketSort.java && java BucketSort ../data/risk_scores.csv
```

## Interview questions

- **Why is bucket sort expected Θ(n) on uniform input?** E[n_i²] = 2 − 1/n for each bucket size n_i, so the n insertion sorts cost Θ(n) in expectation.
- **What is its worst case and when does it happen?** Θ(n²): when most keys land in the same bucket, e.g. all scores between 0.50 and 0.51.
- **How would you handle scores that are not uniform?** Choose bucket boundaries from sample quantiles (as sample sort does) so each bucket gets about the same number of items.
- **Why insertion sort inside buckets?** Buckets are tiny on average, and insertion sort has the smallest overhead on tiny lists; it is also stable.
- **How does bucket sort differ from counting sort?** Counting sort needs small integer keys and counts them; bucket sort handles real-valued keys by grouping ranges and relies on the input distribution.
- **Can bucket sort work for keys outside [0, 1)?** Yes: rescale to [0, 1) using the known minimum and maximum, x' = (x − min)/(max − min + ε).

## Where it is used

- Sorting floating-point values known to be roughly uniform, e.g. hash values or normalised scores
- Histogram-style binning before finer sorting (external sorting, parallel sample sort)
- Graphics: depth sorting of fragments into depth buckets
