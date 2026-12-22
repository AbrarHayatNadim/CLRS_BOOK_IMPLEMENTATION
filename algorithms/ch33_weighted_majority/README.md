<!-- generated -->
# Weighted majority (multiplicative weights): Combining analysts' daily market calls (CLRS 4th ed., §33.2)

**Paradigm:** machine learning; online learning · ▶ **Video:** [weighted_majority.mp4](video/weighted_majority.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/weighted-majority/)

## The real-world problem

Every morning four sources call the **FBM KLCI** up or down: an in-house quant model and three bank research desks. Nobody knows in advance who is reliable. The desk wants one combined call each day that, over time, makes **not many more mistakes than the best source**, whoever that turns out to be.

![Input](docs/img/still_1.png)

## How it works

1. **Start equal:** Every expert gets weight 1.
2. **Vote:** Add the weights of the up-callers and the down-callers; follow the heavier side.
3. **Penalise:** Multiply each wrong expert's weight by (1 − γ).
4. **Result:** Bad experts fade geometrically, so the vote soon follows the good ones.

## Cost

| Measure | Value |
|---|---|
| Per day (n experts) | Θ(n) |
| Total over T days | Θ(nT) |
| Space | Θ(n) |

Mistake bound 2(1 + γ)m* + 2 ln n / γ: total weight shrinks by a factor of at least (1 − γ/2) on each mistake, yet stays at least (1 − γ)^m*.

**Result on the data:** Combined call **4 mistakes in 15 days** (quant model 1, bank desks 6, 7 and 8); no mistakes after day 8; final weights 0.750, 0.178, 0.133, 0.100; bound 13.59.

## Run it

```bash
cd python && python weighted_majority.py && python -m unittest -v test_weighted_majority
cd java && javac WeightedMajority.java && java WeightedMajority ../data/klci_calls.csv
```

## Interview questions

- **Why does a mistake shrink the total weight?** On a mistake at least half the total weight was on the wrong side, and that half is multiplied by (1 − γ), so the total drops by a factor of at least (1 − γ/2).
- **Where does the bound come from?** Total weight is at most n(1 − γ/2)^m and at least the best expert's (1 − γ)^m*; taking logarithms gives m ≤ 2(1 + γ)m* + 2 ln n / γ for γ ≤ 1/2.
- **Why can't a deterministic algorithm beat roughly 2m*?** An adversary can always make the weighted majority wrong; randomised weighted majority (follow an expert with probability proportional to weight) improves the factor to about (1 + γ).
- **How should γ be chosen?** Small γ helps the m* term but makes the 2 ln n / γ term large; with a horizon T, γ around sqrt(ln n / T) balances them.
- **What happens if the best expert changes over time?** Plain weighted majority adapts slowly; variants cap how small weights can get or share weight between experts to track a shifting best expert.

## Where it is used

- Combining forecasts or trading signals (prediction with expert advice, online portfolio selection)
- Boosting: AdaBoost re-weights training examples multiplicatively
- Fast approximate solvers for linear programs, flows and zero-sum games via multiplicative-weights updates
