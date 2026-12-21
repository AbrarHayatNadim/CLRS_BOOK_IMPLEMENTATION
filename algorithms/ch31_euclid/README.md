<!-- generated -->
# Euclid's algorithm: When do all payment cycles line up? (CLRS 4th ed., §31.2)

**Paradigm:** number theory; recursion · ▶ **Video:** [euclid.mp4](video/euclid.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/euclid/)

## The real-world problem

A company's finance team runs **4 recurring payment streams**: payroll every 14 days, a card settlement sweep every 21, office rent every 30 and an equipment loan instalment every 91. Cash planning needs to know **how often all of them fall on the same day**, the busiest day for the bank account.

![Input](docs/img/still_1.png)

## How it works

1. **Invariant:** gcd(a, b) = gcd(b, a mod b): every common divisor of a and b also divides a mod b.
2. **Shrink:** Each call replaces the pair by a smaller one; the remainder is less than b.
3. **Stop:** When b = 0 the answer is a, since gcd(a, 0) = a.
4. **Use:** lcm(a, b) = a / gcd(a, b) × b; dividing first keeps numbers small.

## Cost

| Measure | Value |
|---|---|
| Recursive calls | O(lg b) |
| Bit operations (β-bit inputs) | O(β³) |
| Worst case input | consecutive Fibonacci numbers |
| Extra space | O(lg b) stack (O(1) if iterative) |

Lamé's theorem: if EUCLID(a, b) with a > b ≥ 1 makes k ≥ 1 recursive calls, then a ≥ F(k+2) and b ≥ F(k+1).

**Result on the data:** gcd(14, 21) = 7, gcd(42, 30) = 6, gcd(210, 91) = 7, so all 4 streams fall on the same day every **2730 days** (about 7.5 years), using **12 EUCLID calls and 9 mod operations**.

## Run it

```bash
cd python && python euclid.py && python -m unittest -v test_euclid
cd java && javac Euclid.java && java Euclid ../data/payment_cycles.csv
```

## Interview questions

- **Why is gcd(a, b) = gcd(b, a mod b)?** a mod b = a − ⌊a/b⌋·b is an integer combination of a and b, so every common divisor of a and b divides it; conversely every common divisor of b and a mod b divides a.
- **What is the worst case input?** Consecutive Fibonacci numbers: each quotient is 1, so the numbers shrink as slowly as possible. Lamé's theorem gives O(lg b) calls.
- **Why compute lcm as a / gcd × b rather than a × b / gcd?** Dividing first keeps the intermediate value at most the lcm itself, avoiding overflow in fixed-width integers.
- **What happens if a < b?** The first call computes a mod b = a, so EUCLID(a, b) just becomes EUCLID(b, a): one extra call, then it proceeds normally.
- **How many bit operations for β-bit numbers?** O(β) arithmetic steps, each a division costing O(β²) bit operations with schoolbook arithmetic: O(β³).

## Where it is used

- Reducing fractions and ratios exactly (rational arithmetic, computer algebra)
- Inside RSA key generation, through extended Euclid, to compute modular inverses
- Scheduling: lcm of periods for recurring jobs, gear ratios and calendar cycles
