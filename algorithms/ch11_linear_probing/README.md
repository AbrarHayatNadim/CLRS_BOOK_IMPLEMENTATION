<!-- generated -->
# Linear probing with deletion: Duplicate-payment cache (CLRS 4th ed., §11.5.1)

**Paradigm:** data structure (hashing) · ▶ **Video:** [linear_probing.mp4](video/linear_probing.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/linear-probing/)

## The real-world problem

A payment gateway keeps an in-memory cache of recent **transaction IDs** so a resubmitted payment is rejected instead of charged twice. IDs expire and must be deleted, and lookups must be fast and **cache-friendly**, so the cache is an 11-slot array with **linear probing**.

![Input](docs/img/still_1.png)

## How it works

1. **Probe:** h(k, i) = (h1(k) + i) mod m: try the home slot, then the next ones.
2. **Search:** Stop at the key or at the first empty slot.
3. **Delete:** Empty the slot, then scan forward through the run.
4. **Repair:** Move key k′ back into the hole q when g(k′, q) < g(k′, q′); stop at an empty slot.

## Cost

| Measure | Value |
|---|---|
| Unsuccessful search (expected) | ≈ (1 + 1/(1 − α)²)/2 probes |
| Successful search (expected) | ≈ (1 + 1/(1 − α))/2 probes |
| Delete | O(length of the run) |
| Space | Θ(m) |

Expected bounds are Knuth's classic analysis for linear probing with a random hash function. g(k, q) = (q − h1(k)) mod m is the probe number at which k reaches slot q.

**Result on the data:** 6 IDs cached in 11 slots (**load factor 0.55**); 14 requests in **26 probes**. The two expiries moved **3 keys** back into holes, so 880412 is now found in 1 probe instead of 3, and expired 880190 is correctly reported as not cached.

## Run it

```bash
cd python && python linear_probing.py && python -m unittest -v test_linear_probing
cd java && javac LinearProbing.java && java LinearProbing ../data/payments.csv
```

## Interview questions

- **What is primary clustering?** Occupied slots form long runs; any key hashing into a run must probe to its end and then extends it, so long runs grow faster than short ones. This is why linear probing's expected cost grows like 1/(1 − α)² for unsuccessful searches.
- **Explain the condition g(k′, q) < g(k′, q′).** g(k, q) = (q − h1(k)) mod m is the probe number at which k reaches slot q. If the hole q comes earlier than q′ in k′'s probe order, a search for k′ would stop at the empty hole, so k′ must move into it; otherwise k′'s home lies after the hole and it must stay.
- **Why can the scan stop at the first empty slot?** No key beyond an empty slot can have a probe path that crosses it, because a search for such a key would already have stopped there; so keys after the empty slot never depend on the hole.
- **Why is this better than DELETED markers?** Tombstones are never reclaimed by searches, so after many insert/delete cycles searches get long even when few keys are live. LINEAR-PROBING-HASH-DELETE keeps the table exactly as if the deleted key had never been there in terms of reachability, so the table only contains live keys.
- **Why does linear probing perform well despite clustering?** Modern memory loads a whole cache line at a time, so probing adjacent slots is very cheap compared with following pointers or jumping around as in double hashing.

## Where it is used

- Open-addressing hash maps tuned for cache locality (linear probing is the classic choice in many high-performance hash tables)
- Caches and deduplication tables in networking and payment systems
- Hash tables in GPU and SIMD code, where contiguous memory access matters most
