<!-- generated -->
# Randomized MAX-3-CNF satisfiability: Satisfying most rostering rules (CLRS 4th ed., §35.4)

**Paradigm:** approximation; randomized · ▶ **Video:** [max_3cnf.mp4](video/max_3cnf.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/max-3cnf/)

## The real-world problem

A clinic drafts a Saturday roster for **6 nurses** (Nk = true when nurse k works) under **10 rules**, each linking three nurses: a ward needs one of three people, a budget forbids all three, a trainee needs a mentor. Satisfying as many rules as possible is the NP-hard **MAX-3-CNF** problem; a random roster already satisfies **7/8** of them on average.

![Input](docs/img/still_1.png)

## How it works

1. **Flip:** Set each variable to true with probability 1/2, independently.
2. **One clause:** Three distinct literals are all false with probability 1/8, so a clause holds with 7/8.
3. **Linearity:** E[number satisfied] = Σ 7/8 = 7m/8, no independence between clauses needed.
4. **Ratio:** The optimum is at most m, so optimum / E ≤ 8/7.

## Cost

| Measure | Value |
|---|---|
| Time per run | O(n + m) |
| Approximation ratio | 8/7 in expectation |
| Exact (brute force) | O(2^n · m) |

Each clause must have exactly 3 distinct variables. Derandomizing by conditional expectations gives a deterministic 8/7-approximation.

**Result on the data:** Seed 35 roster N2 and N4 working satisfies **9 of 10** rules (C6 fails). Over 1000 more runs the average is **8.739** vs the predicted 7m/8 = 8.75. Brute-force optimum **10/10**: ratio optimum/expected **1.143 = 8/7**, this run 10/9 = 1.111.

## Run it

```bash
cd python && python max_3cnf.py && python -m unittest -v test_max_3cnf
cd java && javac Max3Cnf.java && java Max3Cnf ../data/roster_clauses.csv
```

## Interview questions

- **Why is the expected number of satisfied clauses exactly 7m/8?** Let Y_i indicate that clause i holds. Its three distinct variables are all set to make every literal false with probability 1/8, so E[Y_i] = 7/8 and by linearity E[ΣY_i] = 7m/8.
- **Why must the three variables in a clause be distinct?** If a clause repeated a variable, or contained x and ¬x, its failure probability would not be 1/8 (it could be 1/4 or 0), and the 7/8 calculation would break.
- **How would you turn this into a deterministic algorithm?** Method of conditional expectations: fix variables one at a time, each time choosing the value that keeps the conditional expected number of satisfied clauses at least as large. The final assignment satisfies ≥ 7m/8.
- **Can any polynomial algorithm guarantee more than 7/8?** No, unless P = NP: Håstad (2001) proved that approximating MAX-3-SAT within 7/8 + ε is NP-hard, so the coin flip is optimal.
- **Does it follow that every 3-CNF formula has an assignment satisfying 7/8 of its clauses?** Yes, the probabilistic method: a random variable cannot always be below its mean, so some assignment satisfies at least 7m/8 clauses. In particular every 3-CNF with fewer than 8 clauses is satisfiable.
- **How many runs until one reaches 7m/8?** A run satisfies at least 7m/8 clauses with probability at least 1/(8m) (Kleinberg and Tardos, Algorithm Design, Section 13.4), so O(m) independent runs suffice in expectation.

## Where it is used

- Quick baselines for scheduling and timetabling formulated as MAX-SAT
- The starting point and random restarts of local-search SAT solvers such as WalkSAT
- A textbook use of the probabilistic method: every 3-CNF has an assignment satisfying ≥ 7/8 of its clauses
