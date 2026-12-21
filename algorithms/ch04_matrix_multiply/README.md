<!-- generated -->
# Standard matrix multiplication: Stress-testing fund portfolios (CLRS 4th ed., §4.1)

**Paradigm:** brute force (triple loop) · ▶ **Video:** [matrix_multiply.mp4](video/matrix_multiply.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/matrix-multiply/)

## The real-world problem

A Kuala Lumpur asset manager runs **4 funds** across 4 asset classes. Risk asks: what does each fund lose under each of **4 stress scenarios**? Holdings (RM million) times per-asset shocks (RM thousand per RM 1 million) gives the whole loss table in one **matrix product**.

![Input](docs/img/still_1.png)

## How it works

1. **Pick a cell:** Cell (i, j) pairs row i of A with column j of B.
2. **Multiply and add:** c_ij = Σ_k a_ik · b_kj: n multiplications per cell.
3. **Repeat for all cells:** n² cells × n products = n³ scalar multiplications.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n³) |
| Rectangular p×q times q×r | Θ(pqr) |
| Extra space | Θ(1) besides C |

Exact with integers; the baseline that recursive and Strassen methods are measured against.

**Result on the data:** Worst loss: **Growth fund in the equity crash, RM 2.41 million**; full 4 × 4 loss table with **64 scalar multiplications**.

## Run it

```bash
cd python && python matrix_multiply.py && python -m unittest -v test_matrix_multiply
cd java && javac MatrixMultiply.java && java MatrixMultiply ../data/holdings.csv ../data/shocks.csv
```

## Interview questions

- **How many scalar multiplications does MATRIX-MULTIPLY do?** Exactly n³ for n × n matrices (pqr for p × q times q × r): n² cells, n products each.
- **Is matrix multiplication commutative?** No. A·B and B·A differ in general (they may not even have the same shape), but it is associative.
- **Can you reorder the loops?** Yes, all 6 orders give the same result; i-k-j order reads B row by row, which is friendlier to the cache in row-major storage.
- **What lower bound applies?** Ω(n²): every one of the n² output cells must be written. Strassen and later methods get below n³ but not below n².
- **Why is it a good fit for stress tests?** Each scenario P&L is linear in holdings, so the whole fund × scenario table is one product and can use optimised BLAS routines.

## Where it is used

- Portfolio risk: positions × factor loadings or scenario shocks
- Graphics: transforming vertices by 4 × 4 matrices
- Neural networks: dense layers are matrix products (GEMM)
