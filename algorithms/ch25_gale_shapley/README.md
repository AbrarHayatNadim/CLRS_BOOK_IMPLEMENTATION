<!-- generated -->
# Gale-Shapley stable matching: Matching new doctors to hospitals (CLRS 4th ed., §25.2)

**Paradigm:** greedy; deferred acceptance · ▶ **Video:** [gale_shapley.mp4](video/gale_shapley.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/gale-shapley/)

## The real-world problem

Five newly graduated doctors must each be placed at one of five hospitals with one house-officer post each. Doctors rank hospitals and hospitals rank doctors. Find a **stable** matching: no doctor and hospital who would both rather be with each other than with their assigned partners.

![Input](docs/img/still_1.png)

## How it works

1. **Propose:** A free resident proposes to the best hospital not yet tried.
2. **Hold:** A free hospital accepts provisionally; a holding hospital keeps whichever resident it ranks higher.
3. **Reject:** The other resident becomes free and moves down their list.
4. **Stop:** When nobody is free the matching is perfect and stable.

## Cost

| Measure | Value |
|---|---|
| Worst case | O(n²) |
| Proposals | at most n² |
| Each proposal | O(1) with a rank table |

Each resident proposes to each hospital at most once. A hospital's partner only ever improves, a resident's only ever gets worse.

**Result on the data:** Stable matching after **10 proposals** (3 trade-ups, 2 rejections): Amira→HKL, Ben→HSA, Chong→HPP, Dinesh→HQE, Eliza→HUSM, with **no blocking pair**. Residents get their 3rd, 2nd, 3rd, 1st and 1st choices: the best any stable matching can give them.

## Run it

```bash
cd python && python gale_shapley.py && python -m unittest -v test_gale_shapley
cd java && javac GaleShapley.java && java GaleShapley ../data/preferences.csv
```

## Interview questions

- **Why does the algorithm terminate?** Each resident proposes to each hospital at most once, so there are at most n² proposals.
- **Why is the result perfect?** If a resident were left free, they proposed to every hospital; a hospital that received a proposal stays matched, so all n hospitals are matched, contradicting that one of n residents is free.
- **Why is it stable?** If resident r prefers hospital h to their match, r proposed to h earlier and was rejected or later dropped, which happens only for someone h ranks higher; a hospital's partner only improves, so h prefers its final partner to r.
- **What does proposer-optimal mean?** Every resident gets the best hospital they have in any stable matching, and every hospital gets its worst stable partner. Here, hospital-proposing gives a different stable matching.
- **Does the order of proposals matter?** No: any order of free proposers yields the same proposer-optimal matching.
- **Can a resident gain by lying?** Not when residents propose: truthful ranking is a dominant strategy for the proposing side (Dubins-Freedman, Roth), but hospitals can sometimes gain by misreporting.

## Where it is used

- Residency and medical-intern matching (the US NRMP uses an applicant-proposing extension)
- School choice in cities such as New York and Boston (student-proposing deferred acceptance)
- Assigning students to courses or projects, and workers to firms, when both sides have preferences
