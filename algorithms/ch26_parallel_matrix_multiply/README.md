<!-- generated -->
# Parallel matrix multiplication: Multi-core portfolio risk: covariance × weights (CLRS 4th ed., §26.2)

**Paradigm:** parallel (parallel loops, fork-join divide-and-conquer) · ▶ **Video:** [parallel_matrix_multiply.mp4](video/parallel_matrix_multiply.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/parallel-matrix-multiply/)

## The real-world problem

A risk engine multiplies an asset **covariance matrix Σ** by a matrix **W** whose columns are model portfolios; each portfolio's variance is then wᵀ(Σw). Compare the two CLRS parallel algorithms on the 4 × 4 case, and predict which one scales better on many cores for the large matrices used in production.

![Input](docs/img/still_1.png)

## How it works

1. **Parallel loops:** All n² cells c_ij are independent: parallel for over i and j; each runs its k-loop serially.
2. **Divide:** Split each matrix into four n/2 × n/2 blocks.
3. **Spawn 8:** Compute 4 block products into C and 4 into a temporary D, all in parallel, then sync.
4. **Add:** A parallel for adds D into C: span Θ(lg n) per level, Θ(lg² n) in total.

## Cost

| Measure | Value |
|---|---|
| Work (both) | Θ(n³) |
| Span, parallel loops | Θ(n) |
| Span, recursive | Θ(lg² n) |
| Parallelism | Θ(n²) vs Θ(n³ / lg² n) |

Exact under the model: loops T1 = n³ + n² − 1, Tinf = n + 2⌈lg n⌉; recursive T1 = (40n³ − 28n² − 5)/7, Tinf = 1 + 2L(L+1) + 5L with L = lg n. The recursive version uses Θ(n²) extra space for D.

**Result on the data:** Σ·W gives portfolio volatilities Cautious **5.47%**, Balanced 8.45%, Growth **12.52%**, Equal 8.85%. For n = 4: loops work 79, span 8; recursive work 301, span 23. From n = 256 the recursive span is smaller (185 vs 272), and at n = 4096 it is 373 vs 4120.

## Run it

```bash
cd python && python parallel_matrix_multiply.py && python -m unittest -v test_parallel_matrix_multiply
cd java && javac ParallelMatrixMultiply.java && java ParallelMatrixMultiply ../data/portfolio_risk.json
```

## Interview questions

- **Why not make the k-loop parallel too?** All k iterations write the same c_ij, so they would race. A parallel reduction would need a tree of additions; CLRS instead keeps the k-loop serial or uses the recursive algorithm.
- **Why does the recursive version need the temporary D?** C11 = A11·B11 + A12·B21: two products write the same block. Writing one into D lets all 8 products run in parallel without a race, at Θ(n²) extra space.
- **Derive the recursive span.** M∞(n) = M∞(n/2) + Θ(lg n): one level of parallel recursion plus the parallel-for add of D, so M∞(n) = Θ(lg² n).
- **What is the parallelism of each?** Loops: Θ(n³)/Θ(n) = Θ(n²). Recursive: Θ(n³ / lg² n).
- **How would Strassen parallelise?** Spawn its 7 products and do its matrix additions with parallel loops: work Θ(n^lg 7) and span Θ(lg² n) (CLRS Section 26.2).

## Where it is used

- Covariance and factor-model calculations in portfolio risk engines (e.g. variance wᵀΣw for many portfolios)
- Blocked, multithreaded matrix multiply in BLAS libraries (OpenBLAS, Intel MKL) behind NumPy and MATLAB
- Dense layers of neural networks, which are batches of matrix multiplications on many cores
