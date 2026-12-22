<!-- generated -->
# Matrix inversion via LUP: Inverting a covariance matrix for the lowest-risk portfolio (CLRS 4th ed., §28.2)

**Paradigm:** numerical; matrices · ▶ **Video:** [matrix_inversion.mp4](video/matrix_inversion.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/matrix-inversion/)

## The real-world problem

An investor splits money across **4 Malaysian asset classes**: a Bursa equity fund, a government bond fund, gold and REITs. Their risk is summarised by a 4 × 4 **covariance matrix S**. The fully invested mix with the lowest volatility is w = S⁻¹1 / (1ᵀS⁻¹1), so we need the **inverse S⁻¹**.

![Input](docs/img/still_1.png)

## How it works

1. **Factor:** LUP-DECOMPOSITION: P S = L U, Θ(n³), done once.
2. **Solve column j:** LUP-SOLVE with b = e_j gives column j of S⁻¹ in Θ(n²).
3. **Repeat:** n columns: Θ(n³) in total, the same order as matrix multiplication.
4. **Use it:** Row sums of S⁻¹, normalised, are the minimum-variance weights.

## Cost

| Measure | Value |
|---|---|
| Inversion | Θ(n³) |
| Factor once | Θ(n³) |
| Each column solve | Θ(n²) |

CLRS 28.2 shows inversion and multiplication have the same asymptotic cost: each can be reduced to the other.

**Result on the data:** S⁻¹ found with 1 factorisation + 4 solves; minimum-variance mix **BOND 83.79%, EQUITY 11.41%, GOLD 2.46%, REIT 2.34%**, volatility **4.40%** a year.

## Run it

```bash
cd python && python matrix_inversion.py && python -m unittest -v test_matrix_inversion
cd java && javac MatrixInversion.java && java MatrixInversion ../data/covariance.csv
```

## Interview questions

- **How do you invert a matrix with LUP?** Factor P A = L U once, then solve A x = e_j for each column j of the identity; the solutions are the columns of A⁻¹. Θ(n³) total.
- **Why not compute A⁻¹ to solve A x = b?** It costs more and loses accuracy; LUP-SOLVE on the factors gives x directly in Θ(n²) after factoring.
- **Why is the inverse of a covariance matrix symmetric?** (S⁻¹)ᵀ = (Sᵀ)⁻¹ = S⁻¹ because S is symmetric.
- **What does CLRS show about inversion versus multiplication?** They have the same asymptotic complexity: a fast multiplication algorithm gives fast inversion and vice versa (Theorems 28.1 and 28.2).
- **Why is the bond entry of S⁻¹ so large?** S⁻¹ measures precision; an asset with tiny variance (bonds) gets a large entry and dominates the minimum-variance portfolio.

## Where it is used

- Minimum-variance and mean-variance portfolio optimisation (Markowitz), which uses the inverse covariance
- Gaussian graphical models and Kalman filters, where the precision matrix S⁻¹ appears directly
- Computing standard errors in regression from (XᵀX)⁻¹
