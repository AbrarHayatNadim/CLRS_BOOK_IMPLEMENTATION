<!-- generated -->
# RSA public-key cryptosystem: Encrypt a payment instruction, sign an app update (CLRS 4th ed., §31.7)

**Paradigm:** number theory; cryptography · ▶ **Video:** [rsa.mp4](video/rsa.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/rsa/)

## The real-world problem

A bank needs one key pair for two jobs: customers' apps **encrypt** a payment instruction (“PAY RM2500”) that only the bank's server can read, and the bank **signs** each mobile-app update so phones reject tampered ones. The key here uses **toy primes below 4000**: it shows the arithmetic and is completely insecure.

![Input](docs/img/still_1.png)

## How it works

1. **Primes:** Draw random odd numbers until MILLER-RABIN accepts: p = 2609, q = 2521.
2. **Keys:** n = p·q, φ = (p−1)(q−1), e coprime to φ, d = e⁻¹ mod φ by EXTENDED-EUCLID.
3. **Encrypt / decrypt:** c = mᵉ mod n, m = cᵈ mod n: inverse permutations of Z_n.
4. **Sign / verify:** σ = hᵈ mod n for a hash h; anyone checks σᵉ mod n = h.

## Cost

| Measure | Value |
|---|---|
| Key generation (β-bit primes) | O(β) expected candidates, each O(s·β³) for Miller-Rabin |
| Public-key operation | O(lg e) multiplications; O(β²) bit ops for small e |
| Secret-key operation | O(β³) bit operations |

Security rests on the difficulty of factoring n; nothing here is secure at toy sizes.

**Result on the data:** p = 2609 and q = 2521 found after testing **5 candidates**; n = 6577289, e = 65537, **d = 4682753**. “PAY RM2500” → ciphertext 1440075 1544685 869392 1342222 737946 → decrypts back to “PAY RM2500”. Update signature σ = 764277 **verifies**; the tampered manifest (2.4.2) is **rejected**.

## Run it

```bash
cd python && python rsa.py && python -m unittest -v test_rsa
cd java && javac RSA.java && java RSA ../data/rsa_setup.json
```

## Interview questions

- **Why does decryption recover m?** e·d = 1 + k·φ(n), so m^(ed) = m·(m^φ(n))^k ≡ m (mod n) by Euler's theorem when gcd(m, n) = 1, and by the Chinese remainder theorem for every m.
- **Why is RSA believed secure?** Recovering d from (e, n) is as hard as factoring n; no efficient classical factoring algorithm is known for 2048-bit moduli.
- **Why not use textbook RSA directly?** It is deterministic and malleable: equal messages give equal ciphertexts, and c·2ᵉ decrypts to 2m. OAEP adds randomness and structure; PSS does the same for signatures.
- **Why is e = 65537 popular?** It is prime and has only two 1 bits, so public-key operations need 16 squarings and 1 multiplication.
- **How is decryption sped up in practice?** With the Chinese remainder theorem: compute modulo p and q separately with half-size exponents and combine, about 4× faster.
- **Why must p and q come from a secure random generator?** Predictable or shared primes let attackers recover them; weak randomness has broken real RSA keys found on the internet.

## Where it is used

- TLS/HTTPS certificates and server authentication (RSA signatures)
- Code signing of software and mobile-app updates
- Key transport in older TLS and in email encryption (S/MIME, OpenPGP)
