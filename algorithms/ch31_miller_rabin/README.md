<!-- generated -->
# Miller-Rabin primality test: Screening candidates for cryptographic keys (CLRS 4th ed., §31.8)

**Paradigm:** number theory; randomized · ▶ **Video:** [miller_rabin.mp4](video/miller_rabin.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/miller-rabin/)

## The real-world problem

Generating an RSA key means drawing random odd numbers until two of them are **prime**. The quick Fermat test is fooled by **Carmichael numbers** such as 561 = 3·11·17. Screen 8 candidates (small, for illustration) and keep only the primes, with an error probability below **2⁻¹⁰**.

![Input](docs/img/still_1.png)

## How it works

1. **Split:** n − 1 = 2ᵗ·u with u odd; x₀ = aᵘ mod n.
2. **Square:** xᵢ = xᵢ₋₁² mod n for i = 1..t, so x_t = aⁿ⁻¹.
3. **Witness:** xᵢ = 1 with xᵢ₋₁ ≠ ±1, or x_t ≠ 1: n is certainly composite.
4. **Repeat:** s random bases; a composite survives all with probability ≤ 2⁻ˢ.

## Cost

| Measure | Value |
|---|---|
| One round (β-bit n) | O(β) multiplications, O(β³) bit operations |
| MILLER-RABIN(n, s) | O(s·β) multiplications, O(s·β³) bit operations |
| Error probability | ≤ 2⁻ˢ (composite declared prime) |

Never wrong on primes. The 2⁻ˢ bound holds for every odd n, including Carmichael numbers; the true rate is far smaller (≤ 4⁻ˢ).

**Result on the data:** Kept **2609, 7919 and 2521** (each passed 10 rounds). Rejected 561, 1105, 2047, 8911 and 7921, each in round 1; **4 of them fooled the Fermat test**, e.g. for 561 the base a = 461 gives 263 → 166 → 67 → 1, and 67² ≡ 1 with 67 ≠ ±1.

## Run it

```bash
cd python && python miller_rabin.py && python -m unittest -v test_miller_rabin
cd java && javac MillerRabin.java && java MillerRabin ../data/key_candidates.json
```

## Interview questions

- **Why does a non-trivial square root of 1 prove n composite?** If n is prime, x² ≡ 1 means n divides (x − 1)(x + 1), so x ≡ ±1. Any other square root of 1 is impossible modulo a prime.
- **What is a Carmichael number and why does it beat the Fermat test?** A composite n with aⁿ⁻¹ ≡ 1 for every a coprime to n, such as 561. Fermat can only catch it with a base sharing a factor with n, which is rare.
- **What is the error probability of MILLER-RABIN(n, s)?** At most 2⁻ˢ for any odd n > 2, because at least half of the bases are witnesses for a composite n; a sharper analysis gives 4⁻ˢ.
- **Can it ever call a prime composite?** No. For prime n every x_i sequence either starts at 1 or passes through n − 1 before reaching 1, and aⁿ⁻¹ ≡ 1, so WITNESS never fires.
- **Is there a deterministic polynomial-time test?** Yes, AKS (2002), but it is much slower in practice; for 64-bit inputs, a fixed set of bases makes Miller-Rabin deterministic.
- **What is the running time?** O(s·β) modular multiplications for a β-bit n, i.e. O(s·β³) bit operations with schoolbook multiplication.

## Where it is used

- Prime generation for RSA and Diffie-Hellman keys (OpenSSL, Java's BigInteger.isProbablePrime)
- Fast primality checks in computer algebra and number theory libraries
- Hash-table sizing and other code that needs primes on the fly
