<!-- generated -->
# Rod cutting: Cutting steel bars for the most revenue (CLRS 4th ed., §14.1)

**Paradigm:** dynamic programming · ▶ **Video:** [rod_cutting.mp4](video/rod_cutting.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/rod-cutting/)

## The real-world problem

A steel service centre in Klang stocks **8 m bars** and sells pieces of 1 to 8 m at different prices. Sold whole, a bar earns RM 86. Which set of cuts earns the **most revenue**? There are 2<sup>7</sup> = 128 ways to cut an 8 m bar.

![Input](docs/img/still_1.png)

## How it works

1. **Recurrence:** r[j] = max over i of p[i] + r[j − i], with r[0] = 0.
2. **Bottom-up order:** Fill r[1], r[2], …, r[n]: each entry only needs shorter, already final entries.
3. **Remember the choice:** s[j] stores the best first piece, so the cuts can be read back.
4. **Trace back:** Cut s[n], then s[n − s[n]], … until nothing is left.

## Cost

| Measure | Value |
|---|---|
| Plain CUT-ROD | Θ(2ⁿ) |
| Memoized (top-down) | Θ(n²) |
| Bottom-up | Θ(n²) |
| Extra space | Θ(n) |

Both DP versions solve each of the n + 1 subproblems once; subproblem j examines j candidates.

**Result on the data:** Cut the 8 m bar into **2 m + 3 m + 3 m** for **RM 94** (RM 86 uncut), with 36 table checks instead of 256 recursive calls.

## Run it

```bash
cd python && python rod_cutting.py && python -m unittest -v test_rod_cutting
cd java && javac RodCutting.java && java RodCutting ../data/steel_bar_prices.csv
```

## Interview questions

- **Why does plain CUT-ROD take exponential time?** It recomputes the same lengths over and over: T(n) = 1 + Σ T(j) for j < n, which gives 2ⁿ calls.
- **Top-down memoization or bottom-up: which is better?** Same Θ(n²) bound. Bottom-up has no recursion overhead; top-down only solves subproblems that are actually needed.
- **How do you recover the cuts, not just the revenue?** Store s[j], the best first piece, then repeatedly cut s[n] and continue with n − s[n].
- **What is the subproblem graph here?** Vertices 0..n with an edge j → j − i for every first piece i; DP visits it in reverse topological order, Θ(n²) edges.
- **How would you add a fixed cost per cut?** Subtract the cost c from every candidate where a cut is made (i < j): r[j] = max(p[j], max over i < j of p[i] + r[j − i] − c).

## Where it is used

- One-dimensional cutting stock in steel, timber and paper mills
- Unbounded knapsack and coin-change style problems (reuse any piece size any number of times)
- Prefix-split DPs such as word segmentation and text justification
