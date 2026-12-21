<!-- generated -->
# Modular exponentiation: Decrypting an RSA message (CLRS 4th ed., §31.6)

**Paradigm:** number theory; repeated squaring · ▶ **Video:** [modular_exponentiation.mp4](video/modular_exponentiation.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/modular-exponentiation/)

## The real-world problem

A server receives the RSA ciphertext **2790** and must compute m = 2790<sup>2753</sup> mod 3233 with its private exponent. Multiplying 2752 times would work for this toy key, but real exponents have **2048 bits**, so naive powering is impossible.

![Input](docs/img/still_1.png)

## How it works

1. **Binary:** Write b in binary, b_k … b_0.
2. **Square:** Each bit doubles the exponent prefix c: value = value² mod n.
3. **Multiply:** On a 1 bit, c = c + 1: value = value · a mod n.
4. **Invariant:** value = a^c mod n; after the last bit c = b.

## Cost

| Measure | Value |
|---|---|
| Modular multiplications | O(lg b) |
| Bit operations (β-bit inputs) | O(β³) |
| Extra space | O(1) numbers below n |

Exactly bitlength(b) squarings and popcount(b) multiplications in this left-to-right form; the 4th edition's recursive version does the same work.

**Result on the data:** 2790<sup>2753</sup> mod 3233 = **65** using **12 squarings and 5 multiplications** (2753 = 101011000001₂) instead of 2752 multiplications; re-encrypting 65<sup>17</sup> mod 3233 gives 2790 back.

## Run it

```bash
cd python && python modular_exponentiation.py && python -m unittest -v test_modular_exponentiation
cd java && javac ModularExponentiation.java && java ModularExponentiation ../data/decrypt_job.json
```

## Interview questions

- **How many multiplications does it take?** bitlength(b) squarings and popcount(b) multiplications, at most 2·⌈lg(b+1)⌉ in total.
- **Why reduce mod n after every step?** (x·y) mod n = ((x mod n)(y mod n)) mod n, so reducing early gives the same answer while keeping numbers below n².
- **What is the loop invariant?** After processing the bits down to i, c is the binary prefix of b and the running value equals a^c mod n.
- **Left-to-right or right-to-left?** Both use O(lg b) multiplications; left-to-right always multiplies by the fixed base a, which suits sliding-window optimisations.
- **Is this safe against timing attacks as written?** No: the extra multiply on 1 bits leaks the exponent's bits through timing. Real libraries use constant-time techniques such as the Montgomery ladder and blinding.

## Where it is used

- RSA encryption, decryption and signatures (TLS/HTTPS certificates)
- Diffie-Hellman key exchange: g^x mod p
- Primality tests such as Fermat and Miller-Rabin
