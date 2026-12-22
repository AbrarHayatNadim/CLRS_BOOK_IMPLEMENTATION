<!-- generated -->
# Online hiring (secretary problem): Accepting a tenant's offer on the spot (CLRS 4th ed., §5.4.4)

**Paradigm:** online algorithm; probabilistic analysis · ▶ **Video:** [online_hiring.mp4](video/online_hiring.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/online-hiring/)

## The real-world problem

A landlord in Petaling Jaya lists a condo. Over **10 days** one prospective tenant a day makes a monthly rent offer and wants an answer immediately; a refused tenant rents elsewhere. The landlord wants the **single best offer** but cannot see the future.

![Input](docs/img/still_1.png)

## How it works

1. **Observe:** Reject the first k offers but remember the best of them: the benchmark.
2. **Leap:** Accept the first later offer above the benchmark (or the last offer if none is).
3. **Analysis:** Pr{best} = (k/n) Σ_{i=k+1..n} 1/(i−1) ≥ (k/n)(ln n − ln k).
4. **Tune k:** The bound peaks at k = n/e, where it equals 1/e ≈ 0.368.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n) worst case (one pass) |
| Success probability | ≥ 1/e ≈ 0.368 with k = n/e |
| Exact for n = 10, k = 3 | 0.3987 |

Assumes the offers arrive in uniformly random order; no strategy that only compares offers can do better than about 1/e as n grows.

**Result on the data:** Observe days 1–3 (benchmark RM 2,350), reject 2,200 and 2,300, **accept T6 at RM 2,600 on day 6: the best offer**. Over 10,000 random orders k = 3 wins **39.97%** (exact 39.87%); n = 100, k = 36: 37.60% vs exact 37.10% and 1/e = 36.79%.

## Run it

```bash
cd python && python online_hiring.py && python -m unittest -v test_online_hiring
cd java && javac OnlineHiring.java && java OnlineHiring ../data/offers.csv
```

## Interview questions

- **Why is the success probability (k/n) Σ 1/(i−1)?** The best is at position i with probability 1/n; for i > k it is chosen iff the best of the first i−1 lies among the first k, probability k/(i−1). Sum over i > k.
- **Why k = n/e?** Bounding the sum by integrals gives Pr ≥ (k/n)(ln n − ln k); differentiating in k gives ln k = ln n − 1, so k = n/e and Pr ≥ 1/e.
- **What happens with k = 0 or k = n − 1?** k = 0 always takes the first offer: success 1/n. k = n − 1 is forced to the last one: also 1/n.
- **What if the order is not random?** An adversary could put the best offer first so the rule always misses it; the analysis needs random order (or the algorithm can randomize if it controls the order).
- **How do you check the formula in code?** Enumerate all n! orders for small n and compare with the formula exactly, then simulate many seeded random orders for larger n.

## Where it is used

- Optimal stopping: house selling, apartment hunting, accepting job offers
- Online auctions and posted-price mechanisms (prophet and secretary variants)
- Choosing when to stop exploring and start exploiting in sequential decisions
