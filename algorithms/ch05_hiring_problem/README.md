<!-- generated -->
# The hiring problem: How often will we replace our contractor? (CLRS 4th ed., §5.1–5.3)

**Paradigm:** randomized algorithm; probabilistic analysis · ▶ **Video:** [hiring_problem.mp4](video/hiring_problem.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/hiring-problem/)

## The real-world problem

A Kuala Lumpur fintech hires a contract developer through an agency. Candidates arrive one at a time; each interview costs RM 200 and whenever a candidate beats the current contractor, the firm **switches** (RM 3,000 in fees and onboarding). The agency sends weaker CVs first, so the firm keeps paying. **Randomizing the order** fixes the expected cost.

![Input](docs/img/still_1.png)

## How it works

1. **HIRE-ASSISTANT:** Interview each candidate; hire whenever they beat the current best.
2. **Indicator variables:** Candidate i is hired iff it is the best of the first i: probability 1/i in random order.
3. **Linearity of expectation:** E[hires] = 1 + 1/2 + … + 1/n = H_n = ln n + O(1).
4. **RANDOMIZED-HIRE-ASSISTANT:** Permute the input first, so the bound holds for every input, not just random ones.

## Cost

| Measure | Value |
|---|---|
| Worst-case hires | n |
| Expected hires (random order) | H_n = ln n + O(1) |
| Expected cost | O(c_i·n + c_h·ln n) |

Running time is Θ(n) either way; the analysis is about how many expensive hire events occur.

**Result on the data:** Agency order: **6 hires, RM 19,600**. Shuffled (seed 2021): Gopal, Farah, Hui Min, **3 hires, RM 10,600**. Over 10,000 shuffles the average is **2.7132 hires vs H₈ = 2.7179**; for n = 100, 5.1996 vs 5.1874.

## Run it

```bash
cd python && python hiring_problem.py && python -m unittest -v test_hiring_problem
cd java && javac HiringProblem.java && java HiringProblem ../data/candidates.csv
```

## Interview questions

- **Why is candidate i hired with probability 1/i?** In a uniformly random order each of the first i candidates is equally likely to be the best of them; candidate i is hired exactly when it is.
- **What is the expected number of hires and why?** By linearity of expectation over indicators X_i, E[X] = Σ 1/i = H_n = ln n + O(1).
- **What is the difference between probabilistic analysis and a randomized algorithm?** Probabilistic analysis assumes the input is random; a randomized algorithm makes its own random choices (here, the shuffle), so the expectation holds for every input.
- **What is the worst case of RANDOMIZED-HIRE-ASSISTANT?** Still n hires, if the shuffle happens to produce increasing order, but that has probability 1/n!.
- **Why do Python and Java print the same averages?** Both use the same 64-bit LCG with the same seed and the same mapping to RANDOM(lo, hi), and averages are formatted with integer arithmetic.

## Where it is used

- Counting record highs (new maxima) in a random sequence, e.g. how often a running best price updates
- Analysing how often a 'keep the best so far' cache or index is rewritten
- Teaching indicator random variables and why randomizing input defeats adversarial orders
