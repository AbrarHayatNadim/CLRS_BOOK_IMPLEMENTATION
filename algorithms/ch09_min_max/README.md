<!-- generated -->
# Simultaneous minimum and maximum: A stock's intraday low and high (CLRS 4th ed., §9.1)

**Paradigm:** order statistics · ▶ **Video:** [min_max.mp4](video/min_max.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/min-max/)

## The real-world problem

A risk report needs each stock's **intraday low and high** from its price ticks. On a full market feed this runs over millions of ticks, so cutting comparisons by a quarter matters. Here: 10 ticks of one Bursa Malaysia stock.

![Input](docs/img/still_1.png)

## How it works

1. **Set up:** Odd n: first tick is both min and max. Even n: compare the first two.
2. **Pair:** Compare the next two ticks with each other.
3. **Smaller vs min:** Only the smaller of the pair can be a new minimum.
4. **Larger vs max:** Only the larger can be a new maximum.

## Cost

| Measure | Value |
|---|---|
| Comparisons | at most 3⌊n/2⌋ |
| Separate scans | 2n − 2 |
| Time | Θ(n) |
| Extra space | Θ(1) |

3⌈n/2⌉ − 2 comparisons are necessary in the worst case, so the pairwise method is optimal.

**Result on the data:** Low **RM 9.36 at 12:00**, high **RM 9.55 at 15:00** with **13 comparisons** instead of 18.

## Run it

```bash
cd python && python min_max.py && python -m unittest -v test_min_max
cd java && javac MinMax.java && java MinMax ../data/ticks.csv
```

## Interview questions

- **How many comparisons does the pairwise method use?** At most 3⌊n/2⌋: 3(n − 1)/2 for odd n and 3n/2 − 2 for even n.
- **Why is that enough?** After comparing a pair, the smaller cannot be the maximum and the larger cannot be the minimum, so each needs only one more test.
- **Is 3n/2 optimal?** Yes. An adversary argument shows ⌈3n/2⌉ − 2 comparisons are needed in the worst case.
- **How many comparisons to find just the minimum?** n − 1, and that is optimal: every other item must lose at least one comparison.
- **Does the gain matter in practice?** On huge streams and in hardware it saves a quarter of comparisons; for small lists, clarity matters more.

## Where it is used

- Intraday high/low (OHLC bars) on market data
- Min-max normalisation of features before machine learning
- Bounding boxes and axis ranges for charts and maps
