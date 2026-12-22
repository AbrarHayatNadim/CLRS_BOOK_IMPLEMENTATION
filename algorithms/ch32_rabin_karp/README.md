<!-- generated -->
# Rabin-Karp matching: Spotting a blacklisted account fragment in transfer references (CLRS 4th ed., §32.2)

**Paradigm:** hashing (rolling fingerprint) · ▶ **Video:** [rabin_karp.mp4](video/rabin_karp.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/rabin-karp/)

## The real-world problem

An anti-mule-account filter scans the digit stream of every transfer reference for **45321**, a fragment of a blacklisted account. Instead of comparing 5 digits at each of 14 shifts, Rabin-Karp keeps each window's value **mod 13** and reads digits only when the remainders agree.

![Input](docs/img/still_1.png)

## How it works

1. **Preprocess:** p = P mod q and t₀ = first window mod q by Horner's rule; h = d^(m−1) mod q.
2. **Roll:** t_{s+1} = (d(t_s − T[s]·h) + T[s+m]) mod q: drop the leading digit, append the next one.
3. **Filter:** If t_s ≠ p the window cannot match: skip it without reading characters.
4. **Verify:** If t_s = p compare characters; a mismatch is a spurious hit.

## Cost

| Measure | Value |
|---|---|
| Preprocessing | Θ(m) |
| Worst-case matching | Θ((n − m + 1)m) |
| Expected matching | O(n + m) with few matches and a large prime q |
| Extra space | Θ(1) |

The worst case needs every window to hit (e.g. T = aⁿ, P = aᵐ). With q larger than m, spurious hits occur about n/q times.

**Result on the data:** Fragment 45321 found at **shift 8**; **2 spurious hits** (shifts 4 and 6) out of 14 windows, so digits were read only **3 times, 7 digit comparisons** in total.

## Run it

```bash
cd python && python rabin_karp.py && python -m unittest -v test_rabin_karp
cd java && javac RabinKarp.java && java RabinKarp ../data/reference_scan.txt
```

## Interview questions

- **What is a spurious hit and how do you handle it?** A window whose value mod q equals p but whose characters differ. Every hit is verified character by character, so results stay exact.
- **Why is the worst case still Θ((n − m + 1)m)?** If every window hits, e.g. T = aⁿ and P = aᵐ, each of the n − m + 1 shifts is verified in full.
- **How should q be chosen?** A large prime (often random) so that dq fits in a machine word; then spurious hits occur roughly once every q windows.
- **Why use Rabin-Karp instead of KMP?** It extends naturally to many patterns at once and to two-dimensional pattern matching, and the rolling hash is useful beyond matching (rsync, chunking).
- **Why do we need h = d^(m−1) mod q?** It is the weight of the leading digit, which must be subtracted before shifting the window left by one digit.

## Where it is used

- Plagiarism and code-clone detection by hashing k-grams of documents (the fingerprinting behind tools such as MOSS)
- rsync's rolling checksum, which finds matching blocks between two file versions
- Searching for many patterns of the same length at once with a hash set of fingerprints
