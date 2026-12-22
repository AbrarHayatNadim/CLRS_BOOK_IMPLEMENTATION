<!-- generated -->
# Greedy set cover: Sourcing parts from the fewest distributors (CLRS 4th ed., §35.3)

**Paradigm:** approximation; greedy · ▶ **Video:** [greedy_set_cover.mp4](video/greedy_set_cover.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/greedy-set-cover/)

## The real-world problem

An electronics assembler in Penang needs **12 component types** for a new board. Seven distributors stock overlapping ranges, and every extra distributor means another contract, invoice stream and delivery. Choose the **fewest distributors** that together stock every part. This is the NP-hard **set-cover** problem.

![Input](docs/img/still_1.png)

## How it works

1. **Count:** For every set S, count |S ∩ U|: the elements it would newly cover.
2. **Choose:** Take the S with the largest count (ties: first listed) into C.
3. **Shrink:** U = U − S, and repeat until U is empty.
4. **Bound:** Charging each element 1/(new elements of the set that covered it) gives |C| ≤ H(d)·|C*|.

## Cost

| Measure | Value |
|---|---|
| Time (simple) | O(|X|·|F|·min(|X|, |F|)) |
| Time (bucketed) | O(Σ |S|) |
| Approximation ratio | H(max |S|) ≤ ln |X| + 1 |
| Exact (brute force) | O(2^|F| · Σ|S|) |

The ln n factor cannot be improved much: unless P = NP no polynomial algorithm achieves (1 − ε) ln n.

**Result on the data:** Greedy orders from **Johor Mega Distribution, Ipoh Electro, Penang Parts** (3). Brute-force optimum: **Penang Parts + KL Tech Supply** (2). Ratio **1.50 ≤ H(7) ≈ 2.59**.

## Run it

```bash
cd python && python greedy_set_cover.py && python -m unittest -v test_greedy_set_cover
cd java && javac GreedySetCover.java && java GreedySetCover ../data/suppliers.csv
```

## Interview questions

- **Where does the H(d) bound come from?** When a set is chosen, charge each newly covered element 1/(number of elements newly covered). Total charge equals |C|. Within any one set S of the optimum, the elements covered later receive charges at most 1/k, 1/(k−1), …, so S collects at most H(|S|). Summing over the optimal sets gives |C| ≤ H(d)·|C*|.
- **Why did greedy lose here?** Johor Mega Distribution stocks 7 parts, more than either optimal distributor's 6, but it takes half of each, so the leftovers need two more orders.
- **Can any polynomial algorithm do much better?** No: unless P = NP, set cover cannot be approximated within (1 − ε) ln n for any ε > 0 (Dinur and Steurer, 2014). Greedy is essentially optimal.
- **How do you make greedy run in linear time?** Keep sets in buckets by their current number of uncovered elements and update counts as elements are covered; the total work is O(Σ|S|).
- **How is vertex cover a special case?** Elements are edges and each vertex is the set of its incident edges. Greedy then gives an O(lg V) ratio, worse than the 2-approximation from a matching.
- **What about weighted sets?** Choose the set with the smallest cost per newly covered element; the same H(d) guarantee holds.

## Where it is used

- Choosing the fewest suppliers, test cases or software packages that cover all requirements
- Selecting base stations or warehouse sites so every customer zone is served
- Picking a small set of features or probes that covers all targets, as in microarray probe design
