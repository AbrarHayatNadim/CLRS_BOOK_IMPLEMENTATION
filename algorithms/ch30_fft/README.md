<!-- generated -->
# Fast Fourier transform: Multiplying big integers by polynomial multiplication (CLRS 4th ed., §30.2)

**Paradigm:** divide and conquer; signal processing · ▶ **Video:** [fft.mp4](video/fft.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/fft/)

## The real-world problem

Cryptography and computer-algebra libraries multiply integers with thousands or millions of digits. Schoolbook multiplication costs Θ(n²) digit products. Treating each number's digits as **polynomial coefficients**, the FFT multiplies them in **Θ(n lg n)**; the animation shows it on **1234 × 5678**, and the code also multiplies two 20-digit numbers.

![Input](docs/img/still_1.png)

## How it works

1. **Divide:** Split coefficients into even and odd indices: A(x) = A_even(x²) + x·A_odd(x²).
2. **Conquer:** Recursively take the DFT of each half at the n/2 squared roots of unity.
3. **Combine:** Butterflies: y_k = y0_k + ω^k y1_k and y_(k+n/2) = y0_k − ω^k y1_k.
4. **Multiply and invert:** Multiply the two DFTs pointwise, run the FFT with ω⁻¹, divide by n, carry.

## Cost

| Measure | Value |
|---|---|
| RECURSIVE-FFT | Θ(n lg n) |
| Polynomial multiplication | Θ(n lg n) |
| Schoolbook multiplication | Θ(n²) |

Recurrence T(n) = 2T(n/2) + Θ(n). Correctness rests on the halving lemma: squaring the n complex n-th roots of unity gives the n/2 complex (n/2)-th roots, each twice.

**Result on the data:** Digit convolution 32 52 61 60 34 16 5 → **1234 × 5678 = 7,006,652** with an 8-point FFT; also 99999999² and a 20-digit × 20-digit product (64-point FFT), all equal to exact big-integer arithmetic.

## Run it

```bash
cd python && python fft.py && python -m unittest -v test_fft
cd java && javac Fft.java && java Fft ../data/numbers.csv
```

## Interview questions

- **Why evaluate at roots of unity rather than at 0, 1, 2, …?** Their squares are again roots of unity of half the order (halving lemma), so the even/odd split recurses: T(n) = 2T(n/2) + Θ(n).
- **What is a butterfly?** The combine step for one k: from y0_k and t = ω^k y1_k produce y0_k + t and y0_k − t, two outputs for one complex multiplication.
- **How do you compute the inverse DFT?** Run the same FFT with ω_n⁻¹ in place of ω_n and divide every result by n.
- **Why pad to a power of 2 at least 2n − 1?** The product of two degree-bound-n polynomials has degree-bound 2n − 1, so it needs that many sample points; a power of 2 keeps the halving recursion exact.
- **How would you make it iterative?** Permute the input into bit-reversed order, then run lg n levels of butterflies bottom-up (ITERATIVE-FFT in CLRS 30.3).

## Where it is used

- Audio, image and radio signal processing (spectra, filtering, OFDM in Wi-Fi and 4G/5G)
- Large-integer multiplication in libraries such as GMP and in record computations of π
- Fast convolution in image filtering, and spectral methods for solving differential equations
