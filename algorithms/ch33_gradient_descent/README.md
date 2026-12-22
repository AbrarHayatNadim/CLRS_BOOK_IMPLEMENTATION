<!-- generated -->
# Gradient descent: Fitting a credit-risk line by gradient descent (CLRS 4th ed., §33.3)

**Paradigm:** machine learning; optimisation · ▶ **Video:** [gradient_descent.mp4](video/gradient_descent.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/gradient-descent/)

## The real-world problem

A card issuer groups customers into 8 segments by **credit utilisation** (10% to 80% of the limit) and observes each segment's **default rate**. It wants a straight-line risk model, default ≈ b + w·x, fitted by minimising the mean squared error with the workhorse of machine learning: **gradient descent**.

![Input](docs/img/still_1.png)

## How it works

1. **Start:** Pick any starting point, here w = b = 0.
2. **Gradient:** ∇f points in the direction of steepest increase of the loss.
3. **Step:** x(t+1) = x(t) − γ ∇f(x(t)) with a fixed step size γ.
4. **Return:** CLRS returns the average of the iterates; for this smooth, strongly convex f the last iterate converges fast too.

## Cost

| Measure | Value |
|---|---|
| Per step (m data points, d parameters) | Θ(md) |
| Steps for convex f, average iterate | O(1/ε²) for error ε (bounded gradients) |
| Steps here (strongly convex, smooth) | O(log(1/ε)) for the last iterate |

The step size matters: too large diverges (γ must be below 2/L for an L-smooth f), too small crawls. Centring the feature x makes the problem well conditioned.

**Result on the data:** After T = 80 steps (γ = 0.05): **w = 0.5167, b = 2.5744**, loss 0.0129 (from 8.045); closed form w = 0.5167, b = 2.5750. Default rate ≈ 2.57% + 0.52 pp per extra 10% of utilisation.

## Run it

```bash
cd python && python gradient_descent.py && python -m unittest -v test_gradient_descent
cd java && javac GradientDescent.java && java GradientDescent ../data/utilisation_defaults.csv
```

## Interview questions

- **Why move against the gradient?** The gradient is the direction of steepest increase; for small γ, f(x − γ∇f) ≈ f(x) − γ‖∇f‖², which is smaller.
- **Why does CLRS return the average iterate?** For a convex f with bounded gradients, the analysis bounds f(x̄) − f(x*) by about ‖x(0) − x*‖ · L / √T with a well-chosen γ, even when the iterates oscillate; the last iterate has no such general guarantee.
- **What goes wrong if γ is too large?** Steps overshoot the minimum; for a quadratic, any γ ≥ 2/λ_max makes the iterates diverge.
- **Why centre the feature?** It decouples w and b, so the Hessian is diagonal and well conditioned; with raw utilisation the valley is long and narrow and convergence is much slower.
- **How does stochastic gradient descent differ?** It uses the gradient of one random example (or a mini-batch) per step: noisier but much cheaper, which is what large-scale machine learning uses.

## Where it is used

- Training logistic regression for credit scoring and other generalised linear models
- Training neural networks (stochastic gradient descent and its variants such as Adam)
- Large-scale least squares and matrix factorisation in recommender systems
