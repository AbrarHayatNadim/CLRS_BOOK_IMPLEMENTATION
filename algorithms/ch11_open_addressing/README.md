<!-- generated -->
# Open addressing (double hashing): A compiler's symbol table (CLRS 4th ed., §11.4)

**Paradigm:** data structure (hashing) · ▶ **Video:** [open_addressing.mp4](video/open_addressing.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/open-addressing/)

## The real-world problem

A compiler translating a small payroll script must record each identifier it meets (rate, hours, gross, epf, socso, ...) and look it up again at every use. Open addressing stores all entries **in one compact array of 13 slots**, resolving collisions by **double hashing**.

![Input](docs/img/still_1.png)

## How it works

1. **Two hashes:** h1(k) = k mod 13 picks the start, h2(k) = 1 + (k mod 11) the jump size.
2. **Insert:** Try h(k, i) = (h1 + i·h2) mod m for i = 0, 1, ... until a free slot.
3. **Search:** Follow the same sequence; stop at the key or at an empty (NIL) slot.
4. **Delete:** Write DELETED, not NIL, so later searches probe past it.

## Cost

| Measure | Value |
|---|---|
| Unsuccessful search (expected) | ≤ 1/(1 − α) probes |
| Successful search (expected) | ≤ (1/α) ln(1/(1 − α)) probes |
| Insert (expected) | ≤ 1/(1 − α) probes |
| Space | Θ(m), no pointers |

Bounds assume independent uniform permutation hashing and no deletions; double hashing behaves close to this in practice. Performance degrades sharply as α → 1.

**Result on the data:** 9 identifiers in 13 slots (**load factor 0.69**); 14 requests in **30 probes**: net needed 4 probes, pcb was rejected after 3, and after hours was deleted net was still found by probing past the DELETED slot.

## Run it

```bash
cd python && python open_addressing.py && python -m unittest -v test_open_addressing
cd java && javac OpenAddressing.java && java OpenAddressing ../data/symbols.csv
```

## Interview questions

- **Why must h2(k) be relatively prime to m?** Otherwise the probe sequence h1 + i·h2 mod m cycles through only m / gcd(h2, m) slots and may miss empty ones. With m prime and 1 ≤ h2 < m every probe sequence is a permutation of all slots.
- **Why can't you just set a deleted slot back to NIL?** Searches stop at NIL. A key inserted later along a probe path that passed through the slot would become unreachable. Here, deleting hours by emptying slot 0 would lose net, whose path is 3 → 0 → 10 → 7.
- **What is the expected number of probes in an unsuccessful search?** At most 1/(1 − α) under the independent uniform permutation hashing assumption: each probe hits an occupied slot with probability about α, giving a geometric series.
- **Why is double hashing better than linear probing?** Two keys with the same h1 usually have different h2, so their probe sequences diverge; linear probing makes all keys that land in a run follow the same path (primary clustering). Linear probing, however, is more cache-friendly.
- **What happens when the table is full?** HASH-INSERT probes all m slots and reports overflow. In practice you grow the table (e.g. double m to the next prime) and reinsert all keys, dropping DELETED markers, before α gets close to 1.

## Where it is used

- Symbol tables and lookup tables where memory is tight (compilers, embedded systems)
- Open-addressing hash maps in standard libraries (e.g. Python's dict and set use open addressing with perturbed probing)
- Hash tables inside database engines and network routers that avoid per-entry allocation
