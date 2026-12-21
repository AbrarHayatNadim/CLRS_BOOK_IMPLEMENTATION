<!-- generated -->
# Rooted trees (left-child, right-sibling): An org chart with any number of reports (CLRS 4th ed., §10.3)

**Paradigm:** data structure · ▶ **Video:** [rooted_trees.mp4](video/rooted_trees.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/rooted-trees/)

## The real-world problem

An HR system stores a company's **org chart**. Managers have anywhere from one to many direct reports, so a fixed number of child slots wastes space or runs out. It must answer headcounts, approval chains and reorganisations.

![Input](docs/img/still_1.png)

## How it works

1. **p:** Points to the parent (manager).
2. **left_child:** Points to the leftmost child (first direct report).
3. **right_sibling:** Points to the next child of the same parent.
4. **Traverse:** Go down left_child, across right_sibling: each pointer once.

## Cost

| Measure | Value |
|---|---|
| Space | Θ(n) |
| Add first child | O(1) |
| List children of x | Θ(number of children) |
| Walk a subtree | Θ(subtree size) |

Reaching the i-th child takes i steps; an array of children gives O(1) access but wastes space when branching varies.

**Result on the data:** Headcount **CFO 3, CTO 4, COO 1**; chain **FE > ENG > CTO > CEO** (4 levels); after moving Treasury: **CFO 2, COO 2**.

## Run it

```bash
cd python && python rooted_trees.py && python -m unittest -v test_rooted_trees
cd java && javac OrgChart.java && java OrgChart ../data/org_chart.csv
```

## Interview questions

- **Why not give each node an array of k child pointers?** k must be fixed in advance: too small fails, too large wastes space on the many nodes with few children. LCRS always uses O(n) space.
- **How do you list all nodes in O(n) time?** Visit a node, then its left_child subtree, then its right_sibling chain; each pointer is followed once (CLRS exercise 10.3). Use an explicit stack to avoid deep recursion.
- **What does the LCRS form look like if you rotate it?** A binary tree: left_child acts as the left pointer and right_sibling as the right. So any rooted tree can be encoded as a binary tree.
- **What does p add?** Upward navigation, such as approval chains or finding depth, in O(depth); without it you must search from the root.
- **What is the cost of moving a subtree?** Unlinking needs the left sibling, found by walking the parent's child chain (O(number of siblings)); re-linking as a first child is O(1).

## Where it is used

- Org charts and reporting hierarchies in HR systems
- File-system directory trees and the DOM (firstChild / nextSibling)
- Parse trees and scene graphs with variable numbers of children
