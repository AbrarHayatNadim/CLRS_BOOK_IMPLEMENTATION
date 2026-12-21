<!-- generated -->
# Optimal binary search tree: A spell-checker's lookup tree for banking chat (CLRS 4th ed., §14.5)

**Paradigm:** dynamic programming · ▶ **Video:** [optimal_bst.mp4](video/optimal_bst.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/optimal-bst/)

## The real-world problem

A spell-checker for a bank's customer chat looks up **5 words** in a binary search tree. Some words (*card*, *loan*) are searched far more often than others (*fee*), and many searches are **misses** that fall between two words. Which BST gives the **fewest comparisons per lookup** on average?

![Input](docs/img/still_1.png)

## How it works

1. **Recurrence:** e[i, j] = min over roots r of e[i, r−1] + e[r+1, j] + w(i, j).
2. **Why add w:** Hanging two subtrees under a root pushes every search in them one level deeper.
3. **Order:** Fill by range size l = 1, 2, …, n; empty ranges cost q (the miss alone).
4. **Rebuild:** root[i, j] records the winner; CONSTRUCT-OPTIMAL-BST recurses on both sides.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n³) |
| Extra space | Θ(n²) |
| Knuth's speed-up | O(n²) (root[i, j−1] ≤ root[i, j] ≤ root[i+1, j]) |

There are Catalan-many BSTs (Ω(4ⁿ / n^(3/2))), so trying them all is hopeless beyond tiny n.

**Result on the data:** Optimal tree **card(bank, loan(fee, rate))**: **2.53 comparisons per lookup** (e[1,5] = 253 per 100), versus 2.84 for the tree rooted at the middle word fee; 35 root checks.

## Run it

```bash
cd python && python optimal_bst.py && python -m unittest -v test_optimal_bst
cd java && javac OptimalBST.java && java OptimalBST ../data/spellcheck_lookups.csv
```

## Interview questions

- **Why does e[i, j] add w(i, j) rather than just the root's probability?** Putting both subtrees under the root makes every node in them one level deeper, adding their whole weight once; plus the root itself at depth 0 costs its own p. Together that is w(i, j).
- **Why not put the most frequent key at the root greedily?** It can push many moderately frequent keys deep. The CLRS example shows greedy choices that are not optimal; the DP checks every root.
- **What are the dummy keys for?** They represent unsuccessful searches that end between two keys; their probabilities q are part of the expected cost.
- **Running time, and can it be improved?** Θ(n³) as written. Knuth showed the optimal root is monotone in i and j, which cuts the work to O(n²).
- **How do you get the tree, not just the cost?** Store root[i, j]; CONSTRUCT-OPTIMAL-BST makes root[1, n] the root and recurses on 1..r−1 and r+1..n.

## Where it is used

- Static dictionaries with known access frequencies (spell-checkers, keyword tables in compilers)
- Lookup tables for codes with skewed query rates, such as bank branch or currency codes
- The same interval DP underlies alphabetic (Hu–Tucker style) codes and decision-tree layouts with ordered keys
