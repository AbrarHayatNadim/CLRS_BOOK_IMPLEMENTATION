<!-- generated -->
# Extended Euclid: Private exponent of a toy RSA key (CLRS 4th ed., §31.2)

**Paradigm:** number theory; recursion · ▶ **Video:** [extended_euclid.mp4](video/extended_euclid.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/extended-euclid/)

## The real-world problem

An RSA key pair is built from two secret primes p, q and a public exponent e. The **private exponent d** must satisfy e·d ≡ 1 (mod φ(n)). For the textbook key p = 61, q = 53, e = 17 (far too small to be secure), find d **without trying all 3120 candidates**.

![Input](docs/img/still_1.png)

## How it works

1. **Down:** Same calls as EUCLID: (a, b) → (b, a mod b), remembering ⌊a/b⌋.
2. **Base:** gcd(a, 0) = a = a·1 + 0·0: return (a, 1, 0).
3. **Up:** From (d′, x′, y′) of the call below: x = y′, y = x′ − ⌊a/b⌋·y′.
4. **Inverse:** If gcd(e, φ) = 1 then d = x mod φ.

## Cost

| Measure | Value |
|---|---|
| Recursive calls | O(lg b) |
| Bit operations (β-bit inputs) | O(β³) |
| Extra space | O(lg b) stack |

Same number of calls as EUCLID; |x| ≤ b and |y| ≤ a, so the coefficients never grow beyond the inputs.

**Result on the data:** EXTENDED-EUCLID(17, 3120) = (1, −367, 2), since 17·(−367) + 3120·2 = 1, so the private exponent is **d = −367 mod 3120 = 2753** (check: 17·2753 = 15·3120 + 1). 6 calls.

## Run it

```bash
cd python && python extended_euclid.py && python -m unittest -v test_extended_euclid
cd java && javac ExtendedEuclid.java && java ExtendedEuclid ../data/toy_rsa_key.json
```

## Interview questions

- **Why does x become the inverse of e?** e·x + φ·y = 1 means e·x − 1 is a multiple of φ, i.e. e·x ≡ 1 (mod φ).
- **Why can x be negative, and what do you do?** The coefficients alternate in sign; reduce with x mod φ (add φ once) to get the representative in [0, φ).
- **When does no inverse exist?** When gcd(e, n) > 1: every a·x + n·y is a multiple of the gcd, so it can never equal 1.
- **How big can x and y get?** Bounded by the inputs (|x| ≤ b, |y| ≤ a for the non-trivial case), so fixed-width integers suffice if a and b fit.
- **Why not compute the inverse with Euler's theorem, e^(φ(m)−1) mod m?** For m = φ(n) that needs φ(φ(n)), i.e. factoring φ(n). Extended Euclid needs no factorization and takes O(lg m) steps.

## Where it is used

- RSA key generation: private exponent d = e⁻¹ mod φ(n) (or mod λ(n))
- Modular division in elliptic-curve cryptography and finite-field arithmetic
- Chinese remainder theorem reconstruction (e.g. RSA-CRT decryption)
