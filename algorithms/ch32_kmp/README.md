<!-- generated -->
# Knuth-Morris-Pratt matching: Detecting a flapping network link (CLRS 4th ed., §32.4)

**Paradigm:** precomputed failure function (amortized analysis) · ▶ **Video:** [kmp.mp4](video/kmp.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/kmp/)

## The real-world problem

A network operations team polls an uplink once a minute (U = up, D = down). A link that alternates **U D U D U** is flapping and should raise an alert. The log arrives poll by poll, so the matcher must read each poll once and still catch **overlapping** flaps.

![Input](docs/img/still_1.png)

## How it works

1. **Prefix function:** π[q] = length of the longest proper prefix of P[1..q] that is also a suffix of it.
2. **Match:** If the next pattern character equals T[i], increase q.
3. **Fall back:** On a mismatch set q = π[q] and retry with the same T[i]; the text index never decreases.
4. **Report:** When q = m report shift i − m and continue from q = π[m].

## Cost

| Measure | Value |
|---|---|
| Prefix function | Θ(m) |
| Matching | Θ(n) |
| Total | Θ(n + m) |
| Extra space | Θ(m) |

Amortized (potential) argument: q rises by at most 1 per text character, and each fallback lowers it, so there are at most n fallbacks in total.

**Result on the data:** π = [0, 0, 1, 2, 3]. Flapping found at **shifts 1, 3 and 9**: alerts at **10:05, 10:07 and 10:13** (the first two overlap). 42 character comparisons, 10 fallbacks, and the log pointer never moved back.

## Run it

```bash
cd python && python kmp.py && python -m unittest -v test_kmp
cd java && javac KMP.java && java KMP ../data
```

## Interview questions

- **What does π[q] mean?** The length of the longest proper prefix of P[1..q] that is also a suffix of P[1..q]: how much of the pattern is still matched after shifting past a mismatch.
- **Why is the matcher Θ(n) even though it has a nested while loop?** Potential argument: q increases by at most 1 per text character and each while iteration strictly decreases it, so the total number of fallbacks is at most n.
- **How does KMP relate to the finite-automaton matcher?** π is a compressed automaton: δ(q, a) can be computed from π on demand, so KMP avoids the Θ(m|Σ|) table.
- **How are overlapping matches found?** After a full match KMP sets q = π[m], keeping the longest border matched, e.g. UDU after UDUDU.
- **Give a use of the prefix function beyond matching.** The smallest period of a string is m − π[m]; this detects repeating units in sequences.

## Where it is used

- Streaming search in logs and network data where input cannot be rewound
- Text editors and command-line search for single patterns with guaranteed linear time
- Finding periods and borders of strings (e.g. the shortest repeating unit of a sequence) via the prefix function
