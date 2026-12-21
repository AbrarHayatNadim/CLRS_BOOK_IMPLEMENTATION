<!-- generated -->
# Matrix-chain multiplication: Ordering the products in a scoring pipeline (CLRS 4th ed., §14.2)

**Paradigm:** dynamic programming · ▶ **Video:** [matrix_chain.mp4](video/matrix_chain.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/matrix-chain/)

## The real-world problem

A fraud-scoring job multiplies a chain of **6 matrices** (a batch of transactions and five linear stages). Matrix multiplication is associative, so every bracketing gives the same result, but the cost differs: left to right needs **162,500** scalar multiplications. Which bracketing is cheapest?

![Input](docs/img/still_1.png)

## How it works

1. **Recurrence:** m[i, j] = min over k of m[i, k] + m[k+1, j] + p(i−1)·p(k)·p(j).
2. **Order:** Fill by chain length l = 2, 3, …, n: one diagonal of the table at a time.
3. **Remember the split:** s[i, j] = the best k, the last multiplication of A_i…A_j.
4. **Read back:** PRINT-OPTIMAL-PARENS recursively brackets (i…s[i,j])(s[i,j]+1…j).

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n³) |
| Extra space | Θ(n²) |
| Brute force | Ω(4ⁿ / n^(3/2)) bracketings |

Θ(n²) subproblems, each trying O(n) splits. Exactly (n³ − n)/6 split checks.

**Result on the data:** Compute **((A1(A2(A3A4)))(A5A6))**: **21,500** scalar multiplications instead of 162,500 left to right (7.6× less work), found with 35 split checks.

## Run it

```bash
cd python && python matrix_chain.py && python -m unittest -v test_matrix_chain
cd java && javac MatrixChain.java && java MatrixChain ../data/scoring_pipeline.csv
```

## Interview questions

- **Why can't we just pick the cheapest product greedily at each step?** A locally cheap product can leave expensive shapes for later; the DP considers every last split with optimal sub-plans on both sides.
- **Why fill the table by chain length?** m[i, j] needs m[i, k] and m[k+1, j], which are shorter chains; increasing l guarantees they are already final.
- **What is the running time and why?** Θ(n²) cells, each trying up to n − 1 splits: Θ(n³) time, Θ(n²) space.
- **How many bracketings are there?** The Catalan number C(n−1), which grows as Ω(4ⁿ / n^(3/2)), so brute force is hopeless for long chains.
- **Does the DP multiply any matrices?** No: it only uses the dimensions p. The actual multiplication happens afterwards in the chosen order.

## Where it is used

- Choosing the evaluation order of matrix chains in numerical and ML libraries (e.g. numpy.linalg.multi_dot)
- Join ordering in database query optimisers (System R style DP over subsets is a close cousin)
- Order of tensor contractions in scientific computing and quantum chemistry
