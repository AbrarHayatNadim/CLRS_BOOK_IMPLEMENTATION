<!-- generated -->
# Modular linear equation solver: Fee reconciliation and calendar questions (CLRS 4th ed., §31.4)

**Paradigm:** number theory · ▶ **Video:** [modular_linear_equations.mp4](video/modular_linear_equations.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/modular-linear-equations/)

## The real-world problem

A back office has four questions of the form **a·x ≡ b (mod n)**: how many 14-sen card fees can leave a total ending in .30? Is a total ending in .50 even possible with a 12-sen fee? Which renewals of an 8-month contract fall in September, and which 30-day instalment lands on a Saturday?

![Input](docs/img/still_1.png)

## How it works

1. **Bézout:** EXTENDED-EUCLID(a, n) = (d, x′, y′) with a·x′ + n·y′ = d.
2. **Test:** a·x mod n is always a multiple of d: solvable iff d | b.
3. **Scale:** x₀ = x′·(b/d) mod n solves a·x ≡ b.
4. **Shift:** All d solutions: x₀ + i·(n/d) mod n for i = 0, …, d − 1.

## Cost

| Measure | Value |
|---|---|
| Arithmetic operations | O(lg n + gcd(a, n)) |
| Bit operations (β-bit n) | O(β³ + d·β²) |
| Extra space | O(lg n) recursion |

The d outputs dominate only when d is large; the extended Euclid call is O(lg n) steps.

**Result on the data:** Fee audit A: **x ∈ {45, 95}** (mod 100). Renewal month: **renewals 1, 4, 7, 10** (mod 12). Fee audit B: **no solution**, since gcd(12, 100) = 4 does not divide 50. Weekday: **instalment 6** (mod 7). 7 solutions in total.

## Run it

```bash
cd python && python modular_linear_equations.py && python -m unittest -v test_modular_linear_equations
cd java && javac ModularLinearEquations.java && java ModularLinearEquations ../data/congruences.csv
```

## Interview questions

- **Why must d divide b?** a·x + n·k is always a multiple of d = gcd(a, n), so a·x mod n is a multiple of d; if d does not divide b no x works.
- **Why are there exactly d solutions?** If x₀ works, so does x₀ + n/d (a·n/d is a multiple of n); within [0, n) that gives d distinct values, and any two solutions differ by a multiple of n/d.
- **Why does x′·(b/d) work?** a·x′ ≡ d (mod n), so multiplying by b/d gives a·x′·(b/d) ≡ b (mod n).
- **How does this relate to the modular inverse?** The inverse is the case b = 1 with gcd(a, n) = 1: a unique solution x′ mod n.
- **What if a ≥ n or a is negative?** Only a mod n matters, so reduce first; the solver works with a mod n and b mod n.

## Where it is used

- Modular inverses and RSA key setup (the case d = 1, b = 1)
- Check-digit and calendar arithmetic (which weekday, which month)
- Solving linear congruences in the Chinese remainder theorem and in linear congruential generator analysis
