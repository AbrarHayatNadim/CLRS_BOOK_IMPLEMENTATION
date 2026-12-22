<!-- generated -->
# Rent-or-buy (waiting for an elevator): Rent or buy a GPU server without knowing the future (CLRS 4th ed., §27.1)

**Paradigm:** online algorithm, competitive analysis · ▶ **Video:** [rent_or_buy.mp4](video/rent_or_buy.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/rent-or-buy/)

## The real-world problem

An analytics team needs a GPU server for a project of unknown length. Renting costs **RM 400 a day**; buying costs **RM 4,000**. Each morning they learn only that the project needs one more day. Which rule keeps the cost close to what they would have paid with hindsight, however long the project turns out to be?

![Input](docs/img/still_1.png)

## How it works

1. **Rent:** Rent while the total rent paid stays below the purchase price.
2. **Buy:** On day t = ⌈B/r⌉ (day 10 here), buy.
3. **Worst case:** The project ends right after buying: paid (t − 1)·r + B = 7,600 against OPT 4,000.
4. **Guarantee:** Ratio 2 − r/B = 1.9; no deterministic rule can do better.

## Cost

| Measure | Value |
|---|---|
| Decision per day | O(1) |
| Competitive ratio | 2 − r/B < 2 |
| Deterministic lower bound | 2 − r/B |

Always renting or buying at once has no bounded ratio (they lose 4× and 3.3× on these projects; more as projects get longer or shorter). Randomising the buying day gives an expected ratio of about e/(e − 1) ≈ 1.58.

**Result on the data:** Break-even buys on **day 10** and is **1.9-competitive**. On 5 past projects its cost is never more than 1.9× hindsight (always renting: up to 4×, buying at once: up to 3.33×).

## Run it

```bash
cd python && python rent_or_buy.py && python -m unittest -v test_rent_or_buy
cd java && javac RentOrBuy.java && java RentOrBuy ../data/gpu_projects.json
```

## Interview questions

- **What is a competitive ratio?** The worst case, over all inputs, of the online algorithm's cost divided by the optimal offline cost on the same input.
- **Why is the worst case d = t?** Before day t the rule pays the same as OPT. Ending right after buying makes it pay (t − 1)r + B while OPT pays min(tr, B); longer projects add nothing for it while OPT stays B.
- **Prove no deterministic rule beats 2 − r/B.** Any rule is 'buy on day t'. The adversary ends the project on day t. If t ≤ B/r the ratio is ((t−1)r + B)/(tr) ≥ 2 − r/B; if t > B/r it is ((t−1)r + B)/B ≥ 2 − r/B.
- **Can randomisation help?** Yes: choosing the buying day from a suitable distribution gives an expected ratio of about e/(e − 1) ≈ 1.58 against an oblivious adversary.
- **Where does this appear in systems?** Spin-then-block locks, reserved vs on-demand cloud instances, and powering down idle devices all trade a rent-like cost against a one-time cost.

## Where it is used

- Cloud capacity: on-demand vs reserved instances, or renting vs buying hardware
- Spin-blocking in operating systems: spin while waiting is cheaper than a context switch, then block
- Turning off idle machines or disks (power management) and TCP acknowledgment delays
