<!-- generated -->
# Radix sort: Bundling cheques by branch code (CLRS 4th ed., §8.3)

**Paradigm:** non-comparison sorting (digit by digit) · ▶ **Video:** [radix_sort.mp4](video/radix_sort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/radix-sort/)

## The real-world problem

A cheque clearing centre receives a batch of deposited cheques and must **bundle them by the 3-digit branch code** of the paying branch, so each branch's cheques travel together. Codes have a fixed length, so radix sort orders them with **d = 3** cheap passes and no comparisons.

![Input](docs/img/still_1.png)

## How it works

1. **Ones:** Stable-sort by the last digit.
2. **Tens:** Stable-sort by the middle digit: ties keep the ones-digit order.
3. **Hundreds:** Stable-sort by the first digit: the codes are now fully sorted.
4. **Why it works:** After pass i the keys are sorted on their last i digits (induction on i).

## Cost

| Measure | Value |
|---|---|
| All cases | Θ(d(n + b)) |
| Extra space | Θ(n + b) |
| Comparisons | none |

With b-bit keys split into r-bit digits: Θ((b/r)(n + 2^r)); choosing r ≈ lg n gives Θ(bn / lg n).

**Result on the data:** After 3 passes: **129, 132, 132, 238, 503, 507, 861, 864**, with CQ2 before CQ8 in the shared 132 bundle; 3 × (8 + 10) = 54 digit operations.

## Run it

```bash
cd python && python radix_sort.py && python -m unittest -v test_radix_sort
cd java && javac RadixSort.java && java RadixSort ../data/cheques.csv
```

## Interview questions

- **Why start from the least significant digit?** Each stable pass refines the order: after pass i keys are sorted on their last i digits, and the final pass on the top digit finishes the job.
- **What goes wrong if the digit sort is not stable?** A later pass could reorder keys with equal digits and destroy the order earlier passes created.
- **What is radix sort's running time?** Θ(d(n + b)) for d digits each taking b values; linear when d is constant and b = O(n).
- **Is radix sort always faster than quicksort?** Not in practice: it is not in place, has worse cache behaviour on large digits, and its constant factors can lose to a good quicksort.
- **How would you sort 32-bit integers with radix sort?** Use r = 8 or 16-bit digits: 4 or 2 counting-sort passes with 256 or 65,536 counters.
- **Could you go most significant digit first?** Yes (MSD radix sort), but you must recurse on each bucket separately; it suits variable-length strings.

## Where it is used

- Sorting fixed-length codes: account numbers, postcodes, phone numbers, dates as YYYYMMDD
- Integer and suffix-array sorting on GPUs and in database engines
- Card sorters: the punched-card machines that inspired the method
