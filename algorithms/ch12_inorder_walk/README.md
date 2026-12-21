<!-- generated -->
# Inorder tree walk: End-of-day account report in account order (CLRS 4th ed., §12.1)

**Paradigm:** tree traversal (recursion) · ▶ **Video:** [inorder_walk.mp4](video/inorder_walk.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/inorder-walk/)

## The real-world problem

A bank branch indexes its accounts in a binary search tree keyed by account number. At close of day the auditor needs a **report sorted by account number** with balances and a total. No sorting step is needed: the tree already holds the order.

![Input](docs/img/still_1.png)

## How it works

1. **Recurse left:** Every key in the left subtree is smaller, so print those first.
2. **Print the node:** Once the left side is done, the node is the next smallest key.
3. **Recurse right:** Then everything larger, in the same way.
4. **Other orders:** Preorder (node first) and postorder (node last) serve backup and aggregation.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n) |
| Extra space (recursion) | O(h) |
| Iterative with explicit stack | Θ(n) time, O(h) space |

Theorem 12.1: the walk takes Θ(n) on an n-node tree. Stack depth is the height h, up to n − 1 for a degenerate tree.

**Result on the data:** Report 1988, 2675, 3104, 4450, 5021, 6032, 7710, 8890 with total **RM203,900** over **8 accounts**; preorder 5021 3104 1988 2675 4450 7710 6032 8890 rebuilds the same index.

## Run it

```bash
cd python && python inorder_walk.py && python -m unittest -v test_inorder_walk
cd java && javac InorderTreeWalk.java && java InorderTreeWalk ../data/accounts.csv
```

## Interview questions

- **Why does an inorder walk of a BST print keys in sorted order?** By induction: the left subtree prints its keys sorted, all of them ≤ x; then x; then the right subtree's keys, all ≥ x.
- **Why is the walk Θ(n) and not O(n lg n)?** Each node is entered once and does constant work besides the recursive calls; CLRS proves T(n) ≤ (c + d)n + c with the substitution method.
- **How much extra memory does it use?** The recursion stack holds one frame per level: O(h), which is Θ(lg n) for a balanced tree but Θ(n) for a path. An explicit stack has the same bound; Morris traversal gets O(1) by temporarily rethreading the tree.
- **Can you rebuild a BST from its preorder walk?** Yes: inserting the keys in preorder reproduces the same shape, because each node is inserted before any of its descendants. Inorder alone cannot, since many BSTs share the same sorted order.
- **Where does postorder help?** Whenever a parent's value depends on its children: subtree totals, heights, evaluating expression trees, or freeing memory.
- **Is tree sort a good sorting algorithm?** It is Θ(n lg n) only if the tree stays balanced; with a plain BST and sorted input it degrades to Θ(n²). A red-black tree fixes the worst case.

## Where it is used

- Listing an ordered map's entries in key order (iterating a Java TreeMap or C++ std::map)
- Range reports and sorted exports from tree-based database indexes
- Tree sort: insert into a BST, then walk inorder
