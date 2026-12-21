<!-- generated -->
# Recursive matrix multiplication: Central kitchen ingredient plan (CLRS 4th ed., §4.1)

**Paradigm:** divide-and-conquer · ▶ **Video:** [matrix_multiply_recursive.mp4](video/matrix_multiply_recursive.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/matrix-multiply-recursive/)

## The real-world problem

A Malaysian café chain's central kitchen preps for **4 outlets**. Tomorrow's orders (portions of 4 dishes per outlet) times the recipe matrix (units of 4 ingredients per portion) gives **each outlet's ingredient list**. Block-by-block multiplication is how large products are split into cache-sized pieces.

![Input](docs/img/still_1.png)

## How it works

1. **Partition:** Split A, B and C into n/2 × n/2 quadrants using row and column offsets.
2. **Recurse 8 times:** C11 += A11·B11 and A12·B21; likewise for C12, C21, C22.
3. **Base case:** For 1 × 1 matrices: c += a · b.
4. **Combine:** Nothing to do: each call adds straight into its quadrant of C.

## Cost

| Measure | Value |
|---|---|
| Recurrence | T(n) = 8T(n/2) + Θ(1) |
| Time | Θ(n³) |
| Recursive calls | 1 + 8 + … + n³ = Θ(n³) |

Same n³ multiplications as the triple loop; copying quadrants instead of index calculation would add Θ(n²) per call but keep Θ(n³).

**Result on the data:** Ingredients KLCC 80/80/95/160, PJ 70/80/85/135, GTN 40/115/95/80, JB 60/65/75/120 (rice/flour/eggs/milk); kitchen total **250 rice, 340 flour, 350 eggs, 495 milk units** with **64 multiplications in 73 calls**.

## Run it

```bash
cd python && python matrix_multiply_recursive.py && python -m unittest -v test_matrix_multiply_recursive
cd java && javac MatrixMultiplyRecursive.java && java MatrixMultiplyRecursive ../data/orders.csv ../data/recipes.csv
```

## Interview questions

- **What is the recurrence and its solution?** T(n) = 8T(n/2) + Θ(1); by the master theorem (case 1, a = 8, b = 2) T(n) = Θ(n^lg 8) = Θ(n³).
- **What is index calculation and why does it matter?** A quadrant is described by its row and column offsets in the original arrays, so partitioning is Θ(1). Copying quadrants costs Θ(n²) per call, giving 8T(n/2) + Θ(n²), still Θ(n³).
- **What if n is not a power of 2?** Pad with zero rows and columns to the next power of 2 (at most doubling n, a constant factor), or split into unequal halves.
- **Why use it if it is not faster than the triple loop?** Its blocks are cache-friendly (cache-oblivious) and the 8 sub-products are independent, so they parallelise well.
- **How many recursive calls happen for n = 4?** 1 + 8 + 64 = 73; the 64 leaves each do one scalar multiplication.

## Where it is used

- Cache-oblivious and blocked matrix multiplication (BLAS level-3 GEMM)
- Parallel matrix multiplication: the 8 sub-products split across cores
- The starting point for Strassen's 7-product method
