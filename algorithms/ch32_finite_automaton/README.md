<!-- generated -->
# Finite-automaton string matching: Detecting a brute-force login signature (CLRS 4th ed., §32.3)

**Paradigm:** automata (precomputed transitions) · ▶ **Video:** [finite_automaton.mp4](video/finite_automaton.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/finite-automaton/)

## The real-world problem

A login monitor watches one account's event stream (F = failed login, S = success, L = logout) for the signature **FFFS**: three failures in a row and then a success, a sign that a guessed password worked. Events arrive one at a time and must never be re-read.

![Input](docs/img/still_1.png)

## How it works

1. **States:** State q = the last q events equal the first q characters of the pattern; m is accepting.
2. **Transition:** δ(q, a) = length of the longest prefix of P that is a suffix of P_q·a.
3. **Build:** COMPUTE-TRANSITION-FUNCTION fills δ once for every state and every symbol.
4. **Scan:** FINITE-AUTOMATON-MATCHER sets q = δ(q, T[i]) per character and reports when q = m.

## Cost

| Measure | Value |
|---|---|
| Preprocessing (CLRS simple) | O(m³ |Σ|) |
| Preprocessing (with prefix function) | O(m |Σ|) |
| Matching | Θ(n) |
| Space | Θ(m |Σ|) |

Each text character is read once with no backtracking, which suits streams. The table grows with the alphabet, which is why KMP stores only the prefix function.

**Result on the data:** Signature FFFS found at **shifts 5 and 10**: alerts at **09:04 and 13:12**. δ took 43 suffix checks to build; the scan took exactly **15 transitions for 15 events**.

## Run it

```bash
cd python && python finite_automaton.py && python -m unittest -v test_finite_automaton
cd java && javac FiniteAutomatonMatcher.java && java FiniteAutomatonMatcher ../data
```

## Interview questions

- **What does state q mean?** That the longest suffix of the text read so far that is also a prefix of P has length q.
- **Why is δ(3, F) = 3 for FFFS and not 0?** After FFF + F the last three events are FFF again, which is the longest prefix of FFFS that is a suffix of FFFF.
- **How does it handle overlapping matches?** From the accepting state δ moves to the longest proper border, so a match can start inside the previous one without re-reading.
- **How fast can δ be built?** CLRS's direct method is O(m³|Σ|); using the prefix function it drops to O(m|Σ|) (Exercise 32.4-8).
- **When would you prefer KMP?** When the alphabet is large: KMP stores only m numbers and still matches in Θ(n) amortized time.

## Where it is used

- Lexical analysers such as lex/flex, which compile token patterns into DFAs
- Network intrusion detection (Snort, Suricata) matching many signatures with Aho-Corasick automata, a multi-pattern generalisation
- Regular-expression engines such as RE2 that scan input in linear time with DFAs
