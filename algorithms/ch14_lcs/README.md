<!-- generated -->
# Longest common subsequence: Diffing two versions of a loan agreement (CLRS 4th ed., §14.4)

**Paradigm:** dynamic programming · ▶ **Video:** [lcs.mp4](video/lcs.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/lcs/)

## The real-world problem

Legal sends **version 2** of a loan agreement. Version 1 had 6 clauses, version 2 has 8. Which clauses survived **in the same order**, and which were removed or added? The longest common subsequence of the two clause lists answers both at once.

![Input](docs/img/still_1.png)

## How it works

1. **Match:** If x_i = y_j, then c[i, j] = c[i−1, j−1] + 1 (arrow ↖).
2. **No match:** Otherwise drop one of them: c[i, j] = max(c[i−1, j], c[i, j−1]) (arrow ↑ or ←).
3. **Row-major order:** Each cell needs only its left, upper and upper-left neighbours.
4. **Trace back:** PRINT-LCS follows the arrows from c[m, n]; every ↖ is a common element.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(mn) |
| Space (tables) | Θ(mn) |
| Length only | Θ(min(m, n)) space with two rows |

PRINT-LCS takes O(m + n) time. Brute force over subsequences of X is Θ(n·2^m).

**Result on the data:** LCS length **5**: Parties, Term, Liability, Law, Signing unchanged. **Removed** Fees (moved), **added** Fees, Privacy, Disputes; 48 table cells filled.

## Run it

```bash
cd python && python lcs.py && python -m unittest -v test_lcs
cd java && javac LCS.java && java LCS ../data/contract_v1.txt ../data/contract_v2.txt
```

## Interview questions

- **Why is the LCS problem suited to dynamic programming?** An LCS of two prefixes contains an LCS of shorter prefixes (optimal substructure), and only (m+1)(n+1) distinct prefix pairs exist (overlapping subproblems).
- **Can you drop the b table?** Yes: from c alone you can tell in O(1) per cell which of the three cases produced c[i, j], so the trace back still runs in O(m + n).
- **How do you save memory if only the length is needed?** Keep two rows (or one row plus a variable): Θ(min(m, n)) space. Hirschberg's algorithm also recovers the LCS in linear space.
- **Is the LCS unique?** Not in general. The tie-break (up when c[i−1, j] ≥ c[i, j−1]) picks one of several optimal subsequences.
- **How does diff turn an LCS into an edit script?** Elements on the LCS are kept; the other elements of the old file are deletions and those of the new file are insertions.

## Where it is used

- File comparison tools such as Unix diff and version-control diffs (line-level LCS)
- Sequence comparison in bioinformatics (the basis of global alignment scoring)
- Record reconciliation: matching transaction or address sequences that differ by insertions and deletions
