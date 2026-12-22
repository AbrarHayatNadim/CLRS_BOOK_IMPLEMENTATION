<!-- generated -->
# LUP decomposition: Pricing a structured note by replication (CLRS 4th ed., §28.1)

**Paradigm:** numerical; matrices · ▶ **Video:** [lup_decomposition.mp4](video/lup_decomposition.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/lup-decomposition/)

## The real-world problem

A bank sells one-year notes whose payoff depends on **4 market scenarios** (crash, slowdown, normal, boom). To price and hedge a note it needs the mix of **4 traded assets** (equity fund, government bond, gold, a put option) that pays exactly the same in every scenario: a 4 × 4 linear system A x = b, solved for several notes.

![Input](docs/img/still_1.png)

## How it works

1. **Pivot:** In column k pick the row with the largest |a_ik| and exchange it into place (record it in π).
2. **Eliminate:** Store multipliers l_ik = a_ik / a_kk below the pivot and update the Schur complement.
3. **Forward:** Solve L y = P b from the top, one unknown per row.
4. **Back:** Solve U x = y from the bottom: x is the replicating portfolio.

## Cost

| Measure | Value |
|---|---|
| LUP-DECOMPOSITION | Θ(n³) |
| LUP-SOLVE (per right-hand side) | Θ(n²) |
| Extra space | Θ(n) for π (in place) |

LU-DECOMPOSITION without pivoting fails on a zero pivot and can be unstable on small ones; partial pivoting keeps every multiplier at most 1 in absolute value.

**Result on the data:** π = boom, crash, normal, slowdown (2 row exchanges). Protected note = **0.5 EQUITY + 0.4808 BOND + 0 GOLD + 0.5 PUT100, price RM 99.5769**; the bear note reuses L and U: −0.3095, 1.5179, −0.2381, 0.4524, price RM 98.3810.

## Run it

```bash
cd python && python lup_decomposition.py && python -m unittest -v test_lup_decomposition
cd java && javac LupDecomposition.java && java LupDecomposition ../data/note_payoffs.csv
```

## Interview questions

- **Why use LUP instead of plain LU?** Plain LU divides by a_kk as it comes; a zero pivot stops it and a tiny one blows up rounding errors. Partial pivoting picks the largest entry so |l_ik| ≤ 1.
- **What is the cost of solving k systems with the same A?** Θ(n³) for the factorisation plus Θ(k n²) for the solves, versus Θ(k n³) if each system were eliminated from scratch.
- **What is the Schur complement here?** After eliminating column k, the remaining (n−k−1)-square block A' − v wᵀ / a_kk; LUP recursively factors it.
- **How is the permutation stored?** As an array π of n indices rather than an n × n matrix; row i of P A is row π[i] of A.
- **When does the replication fail?** When A is singular: some asset is a combination of others, so the market is not complete and some payoffs cannot be replicated.

## Where it is used

- The standard dense linear-system solver (LAPACK's getrf/getrs, numpy.linalg.solve, MATLAB's backslash)
- Circuit simulation (SPICE) and finite-element analysis, which solve many systems with the same matrix
- Replication and pricing in finance, and the Newton steps inside many optimisation solvers
