<!-- generated -->
# Randomized quicksort: Sorting a nearly ordered settlement log (CLRS 4th ed., §7.3)

**Paradigm:** divide-and-conquer; randomized · ▶ **Video:** [randomized_quicksort.mp4](video/randomized_quicksort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/randomized-quicksort/)

## The real-world problem

Before end-of-day reconciliation, a payments team sorts each settlement log by timestamp. Logs arrive **almost in order**, with the odd late record, which is exactly the input that drives last-element quicksort to **Θ(n²)**. Choosing the pivot at random removes that trap.

![Input](docs/img/still_1.png)

## How it works

1. **Pick:** i = RANDOM(p, r): any slot of the subarray is equally likely.
2. **Swap:** Exchange A[i] with A[r], then run the ordinary Lomuto PARTITION.
3. **Recurse:** Sort both sides; a bad pivot is now bad luck, not bad input.
4. **Analysis:** Two items are compared at most once, with probability 2/(j−i+1): about 2n ln n comparisons in expectation.

## Cost

| Measure | Value |
|---|---|
| Expected | Θ(n lg n) on every input |
| Worst case | Θ(n²) (very unlikely) |
| Extra space | O(lg n) expected stack |

The randomness is in the algorithm, not the input: no adversarial order can force the worst case.

**Result on the data:** Log in time order with **16 comparisons vs 26** for plain quicksort; on an already sorted log of 1,000 records, **10,178 vs 499,500**.

## Run it

```bash
cd python && python randomized_quicksort.py && python -m unittest -v test_randomized_quicksort
cd java && javac RandomizedQuicksort.java && java RandomizedQuicksort ../data/settlement_log.csv
```

## Interview questions

- **What exactly is random: the input or the algorithm?** The algorithm. The expected Θ(n lg n) holds for every fixed input, averaged over the pivot choices.
- **Why are two items z_i and z_j compared at most once?** They are compared only when one is the pivot, and a pivot is never compared again after its partition.
- **What is the probability that z_i and z_j are compared?** 2/(j−i+1): they are compared iff one of them is the first pivot chosen from z_i..z_j.
- **Can randomized quicksort still take Θ(n²)?** Yes, with tiny probability, if the random pivots are repeatedly extreme; it is the expected time that is Θ(n lg n).
- **Why seed the generator here?** So Python and Java make identical choices and tests can assert exact counts; in production you would seed from a good entropy source.
- **How does this differ from shuffling the array first?** Both give expected Θ(n lg n); picking a random pivot per call needs no extra pass and is the CLRS choice.

## Where it is used

- Sorting data that may already be ordered, such as time-stamped logs
- Randomized pivots in quickselect for medians and percentiles
- Defence against algorithmic-complexity attacks that feed worst-case inputs
