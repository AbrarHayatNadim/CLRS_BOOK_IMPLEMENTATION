<!-- generated -->
# Strassen's algorithm: Counting two-leg flight itineraries (CLRS 4th ed., §4.2)

**Paradigm:** divide-and-conquer · ▶ **Video:** [strassen.mp4](video/strassen.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/strassen/)

## The real-world problem

A travel platform counts how many **two-leg itineraries** link 4 Malaysian airports to 4 long-haul destinations each day. Flights origin → hub times flights hub → destination is a **matrix product**: every (hub) pair of legs is one itinerary. With thousands of airports such products are large and dense.

![Input](docs/img/still_1.png)

## How it works

1. **Divide:** Split A and B into 2 × 2 grids of n/2 × n/2 quadrants.
2. **10 sums:** Form S1…S10 by adding or subtracting quadrants: Θ(n²) work.
3. **7 products:** P1…P7 = recursive products of quadrants and sums.
4. **Combine:** C11 = P5 + P4 − P2 + P6, C12 = P1 + P2, C21 = P3 + P4, C22 = P5 + P1 − P3 − P7.

## Cost

| Measure | Value |
|---|---|
| Recurrence | T(n) = 7T(n/2) + Θ(n²) |
| Time | Θ(n^lg 7) ≈ Θ(n^2.81) |
| Multiplications for n = 4 | 49 (vs 64) |

More additions and worse constants; in practice it beats the triple loop only for large n, and it needs care with floating-point rounding.

**Result on the data:** KUL has 15/23/30/31 itineraries to DAC/DEL/SYD/NRT; best connected **KUL → NRT, 31 a day**. Strassen used **49 multiplications** (standard: 64) but 198 additions (standard: 48).

## Run it

```bash
cd python && python strassen.py && python -m unittest -v test_strassen
cd java && javac Strassen.java && java Strassen ../data/origin_to_hub.csv ../data/hub_to_dest.csv
```

## Interview questions

- **Derive Strassen's running time.** T(n) = 7T(n/2) + Θ(n²); master theorem case 1 with n^lg 7 dominating n² gives Θ(n^lg 7) ≈ Θ(n^2.81).
- **Why does saving one product help so much?** Each level multiplies the number of subproblems by 7 instead of 8, so the leaves number 7^lg n = n^lg 7 instead of n³.
- **When would you not use Strassen?** For small or sparse matrices, when numerical stability matters (more cancellation in floating point), or when memory for the temporary sums is tight.
- **How do you handle n that is not a power of 2?** Pad with zeros to the next power of 2, or peel off an odd row and column and handle them separately.
- **Is n^2.81 the best known?** No. Later algorithms reach about n^2.37, but with constants too large to be practical; the lower bound is only Ω(n²).

## Where it is used

- Large dense matrix products in scientific computing (Strassen-based GEMM)
- Fast matrix multiplication as a subroutine: matrix inversion, transitive closure, graph path counting
- The ideas behind later fast methods (Coppersmith-Winograd and successors)
