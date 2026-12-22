<!-- generated -->
# Subset sum: exact and approximation scheme: Matching a bank deposit to open invoices (CLRS 4th ed., §35.5)

**Paradigm:** approximation; DP · ▶ **Video:** [subset_sum.mp4](video/subset_sum.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/subset-sum/)

## The real-world problem

A customer pays **RM 7,990** into the company account in one lump sum, with no remittance note. Accounts receivable has **6 open invoices** for that customer and must find the combination the payment settles: the subset whose total is as large as possible but **not above the deposit**. Subset sum is NP-complete; listing all totals doubles with every invoice.

![Input](docs/img/still_1.png)

## How it works

1. **Extend:** L_i = MERGE-LISTS(L_{i−1}, L_{i−1} + x_i): each total either skips or includes invoice i.
2. **Trim:** Drop a total y if a kept total z has z ≤ y ≤ z(1 + δ), with δ = ε/2n.
3. **Cut:** Remove totals above the deposit t.
4. **Bound:** Errors compound at most n times: (1 + ε/2n)^n ≤ e^{ε/2} ≤ 1 + ε, so y*/z* ≤ 1 + ε.

## Cost

| Measure | Value |
|---|---|
| Exact (worst case) | O(2^n) |
| Exact, integer amounts | O(n·t) (pseudo-polynomial) |
| Approximation scheme | O(n² ln t / ε) (polynomial in n, lg t and 1/ε) |

Theorem 35.8. Each trimmed list has at most log_{1+ε/2n} t + 2 elements, so APPROX-SUBSET-SUM is a fully polynomial-time approximation scheme.

**Result on the data:** Approximation (ε = 2/5): **RM 7,890** = INV-103 + INV-104 + INV-105 + INV-106, lists of at most 12 totals. Exact and brute force: **RM 7,990** = INV-102 + INV-104 + INV-105 + INV-106, a perfect match, with lists up to 43 totals. Ratio **1.0127 ≤ 1.4**.

## Run it

```bash
cd python && python subset_sum.py && python -m unittest -v test_subset_sum
cd java && javac SubsetSum.java && java SubsetSum ../data/open_invoices.csv ../data/deposit.csv
```

## Interview questions

- **Why is APPROX-SUBSET-SUM a fully polynomial-time approximation scheme?** For any ε > 0 it returns z* with y*/z* ≤ 1 + ε, and its running time is polynomial in both the input size and 1/ε, because each trimmed list has at most log_{1+ε/2n} t + 2 = O(n ln t / ε) elements.
- **Where does δ = ε/2n come from?** Each of the n trims can lose a factor (1 + δ). After n rounds the loss is (1 + ε/2n)^n ≤ e^{ε/2} ≤ 1 + ε for 0 < ε < 1, which is exactly the guarantee.
- **Why did the approximation miss the perfect match here?** Trimming dropped 2,850 (INV-102) after the second invoice because 2,810 was within 3.3% of it, so no later total could include INV-102. The best total left, RM 7,890, is RM 100 short, well within the 1 + ε guarantee.
- **Isn't subset sum solvable by dynamic programming?** Yes, in O(n·t) time for integer amounts, but t can be exponential in the number of bits, so that is pseudo-polynomial, not polynomial. The problem is NP-complete.
- **Why must sums above t be removed after trimming, not before?** Either order works for correctness; the point is that totals above t can never lead to a feasible answer, so dropping them keeps lists short. CLRS removes them after trimming.
- **How is this used in reconciliation software?** Matching engines try exact combinations for small candidate sets and fall back to tolerance-based or heuristic matching when the number of open items is large.

## Where it is used

- Payment reconciliation: matching deposits and bank lines to open invoices in accounts-receivable software
- Budgeting and knapsack-style selection: fitting projects or orders into a fixed amount
- The trimming technique underlies FPTAS algorithms for knapsack and scheduling problems
