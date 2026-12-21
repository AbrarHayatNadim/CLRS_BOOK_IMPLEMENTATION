<!-- generated -->
# Fractional knapsack: Loading a barge with divisible cargo (CLRS 4th ed., §15.2)

**Paradigm:** greedy · ▶ **Video:** [fractional_knapsack.mp4](video/fractional_knapsack.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/fractional-knapsack/)

## The real-world problem

A coastal barge from Port Klang to Kuching can carry **50 tonnes**. Six bulk commodities (palm oil, diesel, rice, sugar, urea, cocoa) are on offer, each lot with a tonnage and a total value. Bulk goods can be loaded in any amount, so the planner may take part of a lot. Which load earns the most?

![Input](docs/img/still_1.png)

## How it works

1. **Density:** Compute value per tonne v_i / w_i for each lot.
2. **Sort:** Order the lots by density, largest first.
3. **Fill:** Take whole lots in that order while they fit.
4. **Split the last:** Take the fraction of the next lot that fills the remaining space.

## Cost

| Measure | Value |
|---|---|
| Sorting by density | O(n lg n) |
| Greedy fill | Θ(n) |
| Extra space | Θ(n) for the order |

Optimal for the fractional problem; for the 0-1 knapsack greedy can fail and dynamic programming is needed (CLRS Figure 15.3).

**Result on the data:** Load cocoa beans 5 t, crude palm oil 20 t, diesel 15 t and 10 of 30 t of rice: **RM 219k** for all 50 t (whole lots only would give at most RM 200k).

## Run it

```bash
cd python && python fractional_knapsack.py && python -m unittest -v test_fractional_knapsack
cd java && javac FractionalKnapsack.java && java FractionalKnapsack ../data/barge_cargo.csv
```

## Interview questions

- **Why is greedy optimal for the fractional version?** Exchange argument: if an optimal load holds a tonne of lower density while some higher-density cargo is left behind, swapping that tonne raises or keeps the value.
- **Why does it fail for 0-1 knapsack?** Whole lots can leave wasted space. In CLRS Figure 15.3 greedy takes the $60 and $100 items and cannot fit the $120 item, giving $160 versus the optimal $220.
- **Can you avoid the O(n lg n) sort?** Yes: find the weighted median density with linear-time selection and recurse on one side, giving Θ(n) overall.
- **How many items can be fractional in an optimal solution?** At most one: the last item the greedy rule touches.
- **Where is the fractional bound used?** Branch-and-bound for 0-1 knapsack prunes a branch when its fractional relaxation cannot beat the best whole-lot solution found so far.

## Where it is used

- Loading divisible bulk cargo (fuel, grain, edible oil) by value
- Allocating a fixed budget across divisible investments or ad spend by return per unit
- The LP-relaxation bound used inside branch-and-bound solvers for 0-1 knapsack
