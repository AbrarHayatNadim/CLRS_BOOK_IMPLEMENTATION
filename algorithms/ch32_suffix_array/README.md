<!-- generated -->
# Suffix array and LCP array: Finding the longest repeated motif in a DNA read (CLRS 4th ed., §32.5)

**Paradigm:** sorting by prefix doubling · ▶ **Video:** [suffix_array.mp4](video/suffix_array.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/suffix-array/)

## The real-world problem

A lab has a 12-letter DNA read **ACGTTGCACGTA**. Repeated motifs matter for primer design and genome assembly: which motif repeats **longest**, and where? Comparing every pair of positions costs O(n²) pairs; a sorted list of suffixes answers it with one linear scan.

![Input](docs/img/still_1.png)

## How it works

1. **Pairs:** Describe suffix i by (rank of its first l letters, rank of the l letters starting at i + l).
2. **Sort and re-rank:** Sort the pairs; MAKE-RANKS gives equal pairs equal ranks. Now prefixes of length 2l are ordered.
3. **Double:** Repeat with l = 2l until l ≥ n: about lg n rounds.
4. **LCP:** COMPUTE-LCP visits suffixes in text order; each answer is at least the previous one minus 1.

## Cost

| Measure | Value |
|---|---|
| Suffix array (comparison sort) | O(n lg² n) |
| Suffix array (radix sort) | O(n lg n) |
| LCP array | Θ(n) |
| Motif lookup | O(m lg n) |
| Space | Θ(n) |

lg n doubling rounds, each one sort of n pairs. COMPUTE-LCP is linear because l falls by at most 1 per step and never exceeds n.

**Result on the data:** SA = [11, 7, 0, 6, 8, 1, 5, 9, 2, 10, 4, 3], LCP = [0, 1, 4, 0, 1, 3, 0, 1, 2, 0, 1, 1]. Longest repeated motif **ACGT** (length 4) at **positions 0 and 7**; motif CG at positions 1 and 8. 4 sorting rounds, 18 LCP comparisons.

## Run it

```bash
cd python && python suffix_array.py && python -m unittest -v test_suffix_array
cd java && javac SuffixArray.java && java SuffixArray ../data/dna_read.txt
```

## Interview questions

- **Why does prefix doubling work?** The first 2l letters of suffix i are its first l letters followed by the first l letters of suffix i + l; both already have ranks, so a pair of ranks orders 2l letters.
- **How many rounds are needed?** About lg n: after round r the order is correct for prefixes of length 2^r, and once that reaches n all suffixes are distinct.
- **Why is COMPUTE-LCP linear?** If suffix i shares h letters with its predecessor, suffix i + 1 shares at least h − 1 with its own predecessor, so l drops by at most 1 per step and rises at most 2n times in total.
- **How do you find the longest repeated substring?** It is the largest value in the LCP array: two suffixes sharing that many letters start the two copies.
- **Suffix array or suffix tree?** Both support the same queries; suffix arrays use a few integers per character instead of tens of bytes, and are simpler to build and store.

## Where it is used

- Genome analysis and read alignment (BWA and Bowtie build on the related Burrows-Wheeler transform, computed from a suffix array)
- Full-text indexes for fast substring search over large document collections
- Data compression with the Burrows-Wheeler transform (bzip2), and finding repeated phrases or duplicated code
