<!-- generated -->
# Hash functions: division, multiplication, universal: Spreading accounts across database shards (CLRS 4th ed., §11.3)

**Paradigm:** hashing (deterministic and randomized) · ▶ **Video:** [hash_functions.mp4](video/hash_functions.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/hash-functions/)

## The real-world problem

A bank splits its account records across **8 database shards**, choosing the shard by hashing the account number. The legacy numbering scheme makes every account number a **multiple of 16**, so a naive hash can send everything to one server.

![Input](docs/img/still_1.png)

## How it works

1. **Division:** h(k) = k mod m: fast, but choose m prime, away from powers of 2.
2. **Multiply-shift:** h(k) = (k·a mod 2^w) >> (w − ℓ) for m = 2^ℓ: every bit of k affects the result.
3. **Universal:** h_ab(k) = ((ak + b) mod p) mod m with random a, b: any two keys collide with probability ≤ 1/m.
4. **Measure:** Count keys per bucket and colliding pairs, Σ C(load, 2).

## Cost

| Measure | Value |
|---|---|
| Evaluate h(k) | O(1) word operations |
| Colliding pairs, random function | C(n,2)/m expected |
| Universal family H_pm | Pr[h(k) = h(l)] ≤ 1/m |

Any fixed hash function has a bad input set of n keys that all collide (if |U| ≥ nm); universal hashing picks the function at random so no single input is bad for most choices.

**Result on the data:** Division k mod 8: loads 12 0 0 0 0 0 0 0, **66 colliding pairs**; multiply-shift: max load 3, **7 pairs**; universal (a = 97,797,047, b = 592,151,360): max load 4, **12 pairs**. Ideal for a random function: 8.25.

## Run it

```bash
cd python && python hash_functions.py && python -m unittest -v test_hash_functions
cd java && javac HashFunctions.java && java HashFunctions ../data/accounts.csv
```

## Interview questions

- **Why is m = 2^ℓ a bad choice for the division method?** k mod 2^ℓ is just the lowest ℓ bits of k, so keys that agree in their low bits (like multiples of 16 here) all collide. A prime m not close to a power of 2 uses all the bits.
- **What does it mean for a family of hash functions to be universal?** For every pair of distinct keys k ≠ l, at most |H|/m of the functions in H map them to the same slot, i.e. a randomly chosen h makes them collide with probability at most 1/m.
- **Why is ((ak + b) mod p) mod m universal?** For distinct k, l modulo a prime p, the map (a, b) → (ak + b, al + b) mod p is a bijection onto pairs r ≠ s, so (r, s) is uniformly distributed; then at most about (p − 1)/m of the values s collide with r after reducing mod m, giving probability ≤ 1/m.
- **The universal function on your data gave 12 colliding pairs, more than 8.25. Is that a failure?** No. 8.25 is the expectation over the random choice of (a, b); a single draw can be above or below it. The guarantee is that no input is bad for most draws, and you can re-draw (rehash) if a table becomes unbalanced.
- **How do you keep Python and Java results identical?** Avoid built-in hash functions, write the arithmetic explicitly, use 64-bit longs with masking (low 32 bits of a wrapped product are still exact) and floorMod, and draw the random parameters from an explicit generator (MINSTD).
- **Why does multiply-shift take the high bits of the low word rather than the low bits?** The high bits of k·a mod 2^w depend on all bits of k, while the low bits depend only on the low bits of k, so taking low bits would bring back the division-method problem.

## Where it is used

- Database sharding and partitioning by hashed key (e.g. hash partitioning in distributed databases)
- Hash tables in language runtimes, which mix the key's bits before indexing a power-of-2 table
- Randomized hashing against hash-flooding denial-of-service attacks (e.g. keyed hashes such as SipHash)
