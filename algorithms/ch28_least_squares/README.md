<!-- generated -->
# Least-squares approximation: Fitting a government bond yield curve (CLRS 4th ed., §28.3)

**Paradigm:** numerical; regression · ▶ **Video:** [least_squares.mp4](video/least_squares.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/least-squares/)

## The real-world problem

A bond desk sees Malaysian Government Securities yields at only **6 maturities** (1 to 10 years). To price a bond of any other maturity it needs a smooth **yield curve** y(t) = c₀ + c₁t + c₂t² that fits the quotes as closely as possible, not through them exactly.

![Input](docs/img/still_1.png)

## How it works

1. **Design matrix:** Row i of A holds the basis functions at t_i: 1, t_i, t_i².
2. **Normal equations:** Zero gradient of ‖Ac − y‖² gives (AᵀA) c = Aᵀy.
3. **Solve:** c = A⁺y with A⁺ = (AᵀA)⁻¹Aᵀ, via LUP-SOLVE.
4. **Check:** Residuals are orthogonal to every column of A.

## Cost

| Measure | Value |
|---|---|
| Form AᵀA (m points, n basis functions) | Θ(m n²) |
| Solve the n × n system | Θ(n³) |
| Evaluate the curve | Θ(n) per point (Horner) |

AᵀA is symmetric positive definite when A has full column rank (CLRS 28.3). In practice QR or SVD is preferred for ill-conditioned bases, since forming AᵀA squares the condition number.

**Result on the data:** y(t) = **2.994105 + 0.136330 t − 0.005808 t²**, SSE 0.002075 (a straight line: 0.015018). Curve gives **4y 3.447%** and 8y 3.713%.

## Run it

```bash
cd python && python least_squares.py && python -m unittest -v test_least_squares
cd java && javac LeastSquares.java && java LeastSquares ../data/mgs_yields.csv
```

## Interview questions

- **Where do the normal equations come from?** Differentiate ‖Ac − y‖² with respect to c and set it to zero: 2Aᵀ(Ac − y) = 0, so AᵀA c = Aᵀy.
- **When is AᵀA invertible?** When the columns of A are linearly independent (full column rank); then AᵀA is symmetric positive definite.
- **What is the pseudoinverse?** A⁺ = (AᵀA)⁻¹Aᵀ; c = A⁺y is the least-squares solution, and A⁺ = A⁻¹ when A is square and invertible.
- **Why might a numerical analyst avoid the normal equations?** Forming AᵀA squares the condition number; QR or SVD solve the same problem more stably.
- **What does the orthogonality of residuals mean?** Ac is the projection of y onto the column space of A, so the leftover y − Ac is perpendicular to every column.

## Where it is used

- Linear regression in statistics and econometrics (ordinary least squares)
- Curve fitting in finance and engineering, e.g. yield curves and calibration of sensors
- Trend lines and polynomial smoothing for forecasting sales and demand
