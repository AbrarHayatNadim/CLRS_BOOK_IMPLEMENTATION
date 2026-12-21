<!-- generated -->
# Random permutation (Fisher-Yates): Surprise audit visiting order (CLRS 4th ed., §5.3)

**Paradigm:** randomized algorithm · ▶ **Video:** [random_permutation.mp4](video/random_permutation.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/random-permutation/)

## The real-world problem

A bank's internal audit team visits **6 Klang Valley branches** unannounced. If the order were predictable, the last branches could tidy up first. The team needs a **truly uniform random order**, and a test that the shuffle is fair.

![Input](docs/img/still_1.png)

## How it works

1. **Pick:** For position i, choose j = RANDOM(i, n) among the items not yet placed.
2. **Swap:** Swap A[i] and A[j]: position i is now final.
3. **Invariant:** Before step i, A[1..i−1] is each (i−1)-permutation with probability (n−i+1)!/n!.
4. **Test:** A chi-square test compares observed order counts with the uniform expectation.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n) |
| Random numbers | n calls to RANDOM |
| Extra space | Θ(1) (in place) |

Exactly n!/1 equally likely choice sequences map one-to-one onto the n! orders; the naive variant has n^n sequences, which n! does not divide for n > 2.

**Result on the data:** Audit order **SBJ → BSR → SHA → CHR → KLS → KLG**. 120,000 shuffles: RANDOMLY-PERMUTE χ² = **15.92** (below 35.17: consistent with uniform); the naive swap χ² = **3918.26** (biased: some orders 3,625 times, others 7,179).

## Run it

```bash
cd python && python random_permutation.py && python -m unittest -v test_random_permutation
cd java && javac RandomPermutation.java && java RandomPermutation ../data/branches.csv
```

## Interview questions

- **Why is RANDOMLY-PERMUTE uniform?** There are n·(n−1)·…·1 = n! equally likely choice sequences and each yields a different permutation, so each permutation has probability 1/n!. CLRS proves it with a loop invariant over i-permutations.
- **Why is swapping with RANDOM(1, n) biased?** It has n^n equally likely runs; for n > 2, n! does not divide n^n, so the orders cannot all be equally likely. For n = 3: 27 runs over 6 orders, counts 4 or 5.
- **How would you test a shuffle?** Shuffle a small array many times, count each order, and run a chi-square goodness-of-fit test against the uniform distribution (here 23 degrees of freedom).
- **What else can go wrong in practice?** A weak or badly seeded random generator, or modulo bias when mapping random bits to a range; for 52 cards, 52! needs about 226 bits of state.
- **How do you pick a random sample of k items?** Run only the first k iterations of the loop: A[1..k] is then a uniform random k-subset in random order (or use reservoir sampling for a stream).

## Where it is used

- Shuffling questions, playlists and card decks (e.g. Python's random.shuffle, Java's Collections.shuffle)
- Random assignment in A/B tests and clinical trials
- Random sampling and audit selection, and randomizing input before quicksort or the hiring problem
