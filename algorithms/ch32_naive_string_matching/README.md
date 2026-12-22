<!-- generated -->
# Naive string matching: Screening payments for a scam keyword (CLRS 4th ed., §32.1)

**Paradigm:** brute force · ▶ **Video:** [naive_string_matching.mp4](video/naive_string_matching.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/naive-string-matching/)

## The real-world problem

Before a card payment is released, the bank screens its description for a scam keyword such as **GIFT** (gift-card scams are a common fraud typology). Six descriptions arrive in a batch; each one must be checked for **every** place the keyword occurs.

![Input](docs/img/still_1.png)

## How it works

1. **Align:** Place the keyword under the text at shift s = 0, 1, …, n − m.
2. **Compare:** Check characters left to right; stop at the first mismatch.
3. **Report:** If all m characters agree, report shift s.
4. **Slide:** Move the keyword one place right and repeat, never reusing what was learned.

## Cost

| Measure | Value |
|---|---|
| Preprocessing | none |
| Worst case | Θ((n − m + 1)m) |
| Typical text | close to Θ(n) when mismatches come early |
| Extra space | Θ(1) |

Worst case is T = aⁿ, P = aᵐ⁻¹b: every shift compares all m characters. KMP and finite automata avoid this by reusing matched characters.

**Result on the data:** Keyword GIFT: **3 of 6 transactions flagged** (TXN02 at shift 7, TXN04 at shifts 6 and 11, TXN05 at shift 5), **4 matches with 87 character comparisons**.

## Run it

```bash
cd python && python naive_string_matching.py && python -m unittest -v test_naive_string_matching
cd java && javac NaiveStringMatcher.java && java NaiveStringMatcher ../data
```

## Interview questions

- **What is the worst case and which input causes it?** Θ((n − m + 1)m), e.g. T = aaaa…a and P = aa…ab: every shift matches m − 1 characters before failing.
- **Why can it be fast in practice?** On natural text most shifts fail at the first or second character, so the expected cost is close to linear.
- **Does it find overlapping matches?** Yes: every shift is tested independently, so in AAAA the pattern AA is found at 0, 1 and 2.
- **What information does it throw away?** After matching q characters it knows T[s..s+q−1] = P[0..q−1], but restarts from scratch at s + 1. The prefix function of KMP keeps exactly that information.
- **How would you screen for many keywords at once?** Use Rabin-Karp with a hash set of keyword fingerprints, or an Aho-Corasick automaton, instead of one pass per keyword.

## Where it is used

- Find-in-page and editor search over short texts, where building tables would cost more than it saves
- Keyword and watch-list screening of short payment descriptions
- The correctness baseline used to test faster matchers (KMP, Rabin-Karp, Boyer-Moore)
