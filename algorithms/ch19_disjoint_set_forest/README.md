<!-- generated -->
# Disjoint-set forest (union by rank, path compression): Merge duplicate customer records (CLRS 4th ed., §19.3)

**Paradigm:** data structure; union-find · ▶ **Video:** [disjoint_set_forest.mp4](video/disjoint_set_forest.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/disjoint-set-forest/)

## The real-world problem

A bank holds customer records from its branch, app, card and insurance systems. Two records that share an **email or phone number** belong to the same person, and so do chains of such links. How many real customers are there, and which records are theirs?

![Input](docs/img/still_1.png)

## How it works

1. **MAKE-SET:** Every record starts as its own one-node tree with rank 0.
2. **FIND-SET:** Follow parent pointers to the root, then point every node on the path straight at the root (path compression).
3. **LINK by rank:** The root of lower rank goes under the other root; on a tie the new root's rank grows by 1.
4. **UNION:** LINK(FIND-SET(x), FIND-SET(y)) merges two customers when a shared contact is found.

## Cost

| Measure | Value |
|---|---|
| MAKE-SET | O(1) |
| LINK | O(1) |
| m operations, n MAKE-SETs | O(m α(n)) |
| Union by rank alone | O(m lg n) |
| Space | Θ(n) |

α(n) is the inverse Ackermann function, at most 4 for any practical n (CLRS Theorem 19.14).

**Result on the data:** 9 records collapse into **3 customers**: {R1, R2, R3, R4, R5, R7}, {R6, R8} and {R9}. It took 6 links; the largest tree reached rank 2 and one path compression flattened R4 under the root R1.

## Run it

```bash
cd python && python disjoint_set_forest.py && python -m unittest -v test_disjoint_set_forest
cd java && javac DisjointSetForest.java && java DisjointSetForest ../data/customer_records.csv
```

## Interview questions

- **What does union by rank guarantee on its own?** A root of rank k has at least 2^k nodes, so every tree has height at most lg n and FIND-SET is O(lg n).
- **What does path compression add?** Every node on a FIND-SET path is pointed straight at the root, so later finds are nearly free; together the cost is O(m α(n)).
- **Why is rank not updated by path compression?** Rank is only an upper bound on height; compression can lower heights, and the analysis needs ranks to stay fixed once a node is not a root.
- **How would you answer 'are these two records the same customer?'** Compare FIND-SET of both; they are the same customer exactly when the roots are equal.
- **How is union-find used in Kruskal's algorithm?** Edges are scanned in weight order; an edge is kept only if its endpoints have different roots, and then their sets are united.

## Where it is used

- Entity resolution and record linkage: merging customer or patient records that share identifiers
- Kruskal's minimum-spanning-tree algorithm (CLRS 21.2)
- Connected components in a growing graph, and image segmentation / connected-component labelling
