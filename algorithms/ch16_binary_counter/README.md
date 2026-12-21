<!-- generated -->
# Binary counter (amortized INCREMENT): Wear on an ATM's transaction counter (CLRS 4th ed., §16.1–16.3)

**Paradigm:** amortized analysis · ▶ **Video:** [binary_counter.mp4](video/binary_counter.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/binary-counter/)

## The real-world problem

An ATM numbers its withdrawals with a **6-bit counter** kept in flash memory, where every bit write wears the chip. One increment can rewrite every bit (011111 → 100000). How many writes does a **withdrawal cost on average**?

![Input](docs/img/still_1.png)

## How it works

1. **INCREMENT:** Reset the trailing 1 bits to 0, then set the first 0 bit to 1.
2. **Aggregate:** A[i] flips ⌊n/2ⁱ⌋ times, so the total is below n·(1 + 1/2 + 1/4 + …) = 2n.
3. **Accounting:** Charge 2: 1 sets a bit, 1 is stored on it to pay for its later reset.
4. **Potential:** Φ = number of 1 bits. Resetting t bits and setting 1 gives amortized cost (t + 1) + (1 − t) = 2.

## Cost

| Measure | Value |
|---|---|
| One INCREMENT, worst case | Θ(k) |
| n INCREMENTs from 0 | O(n) |
| Amortized per INCREMENT | O(1) |
| From a non-zero start | ≤ 2n + Φ₀ flips |

With DECREMENT also allowed, a counter can flip Θ(k) bits on every call (CLRS Exercise 16.1-2).

**Result on the data:** 16 withdrawals cost **31 bit writes** in total, under the bound 2n = 32, though one carry rewrote 5 bits. A[0] was written 16 times, A[1] 8, A[2] 4, A[3] 2, A[4] once. Final counter 010000 = 16.

## Run it

```bash
cd python && python binary_counter.py && python -m unittest -v test_binary_counter
cd java && javac BinaryCounter.java && java BinaryCounter ../data/atm_withdrawals.csv
```

## Interview questions

- **What is the worst-case cost of one INCREMENT, and of n of them?** One call can flip all k bits, Θ(k). But n calls from zero flip fewer than 2n bits in total, so O(n).
- **Prove the 2n bound with the aggregate method.** Bit A[i] flips every 2ⁱ-th increment, ⌊n/2ⁱ⌋ times; summing over i gives less than n·Σ 1/2ⁱ = 2n.
- **What potential function do you use?** The number of 1 bits. INCREMENT resets t bits and sets at most one, so ΔΦ ≤ 1 − t and the amortized cost is at most 2.
- **What if the counter starts at a non-zero value?** Φ₀ can be up to k, so the total is at most 2n + Φ₀ − Φₙ ≤ 2n + k: still O(n) once n = Ω(k).
- **What breaks if DECREMENT is allowed?** Alternating INCREMENT and DECREMENT at 2^(k−1) flips all k bits each time, giving Θ(nk).

## Where it is used

- Hardware counters and timers (performance counters, program counters)
- Binomial heaps and binary-counter-style structures, whose merges mirror binary addition carries
- Wear analysis for counters kept in flash or EEPROM, where the number of bit writes matters
