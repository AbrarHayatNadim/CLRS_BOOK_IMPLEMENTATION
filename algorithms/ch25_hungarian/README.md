<!-- generated -->
# Hungarian algorithm (assignment problem): Assigning auditors to client sites (CLRS 4th ed., §25.3)

**Paradigm:** primal-dual; augmenting paths with vertex labels · ▶ **Video:** [hungarian.mp4](video/hungarian.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/hungarian/)

## The real-world problem

An audit firm sends five auditors to five client sites in Klang, Shah Alam, Seremban, Ipoh and Melaka this week, one auditor per site. Each auditor has a different travel cost to each site. Find the assignment with the **minimum total travel cost**.

![Input](docs/img/still_1.png)

## How it works

1. **Feasible labels:** y(auditor) + y(site) ≤ cost for every pair; pairs with equality are tight.
2. **Match tight pairs:** Grow a matching using only tight pairs, by augmenting paths (BFS).
3. **Relabel:** When stuck, shift labels by δ, the smallest slack, to create a new tight pair.
4. **Stop:** A perfect matching on tight pairs costs exactly the label sum, so it is optimal.

## Cost

| Measure | Value |
|---|---|
| Worst case | O(n³) |
| One augmentation | O(n²) |
| Brute force | Θ(n · n!) |

n augmentations, each with O(n) relabels whose σ updates cost O(n) each. CLRS states it for maximum weight; minimum cost uses w = −cost.

**Result on the data:** Minimum total travel cost **RM 390**: Aida→Melaka 40, Bryan→Klang 80, Chitra→Shah Alam 100, Darren→Ipoh 50, Esther→Seremban 120, after 3 relabels and 2 augmentations. The final labels also sum to **390**, proving optimality.

## Run it

```bash
cd python && python hungarian.py && python -m unittest -v test_hungarian
cd java && javac Hungarian.java && java Hungarian ../data/travel_cost.csv
```

## Interview questions

- **Why is the final matching optimal?** Any perfect matching M′ has cost Σ cost ≥ Σ (y(l) + y(r)) = Σ y by feasibility. The algorithm's matching uses only tight pairs, so its cost equals Σ y.
- **Why does relabelling keep the labelling feasible?** δ is the smallest slack from explored auditors to unexplored sites. Raising explored rows and lowering explored columns by δ keeps pairs inside the explored set unchanged, lowers slack only on explored-row/unexplored-column pairs (by at most their slack), and raises it elsewhere.
- **Why do matched pairs stay tight after relabelling?** A matched site is explored exactly when its auditor is, so both labels move by δ in opposite directions.
- **How does it relate to linear programming?** The labels are dual variables of the assignment LP; the algorithm keeps dual feasibility and grows a primal matching on tight constraints until complementary slackness holds.
- **How do you handle a rectangular or maximisation problem?** Pad with dummy rows or columns of cost 0 for rectangular inputs; for maximisation use cost = −weight (or CLRS's form with h directly).
- **What is the running time?** n augmentations, each with O(n) label changes whose slack updates cost O(n), plus O(n²) BFS work: O(n³).

## Where it is used

- Assigning staff, vehicles or machines to jobs at minimum total cost
- Multi-object tracking: matching detections between video frames
- Solving linear-assignment subproblems in operations research and logistics
