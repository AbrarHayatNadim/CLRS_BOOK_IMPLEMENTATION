<!-- generated -->
# Red-black tree: Order book price levels that stay balanced (CLRS 4th ed., §13.1–13.4)

**Paradigm:** data structure (balanced search trees) · ▶ **Video:** [red_black_tree.mp4](video/red_black_tree.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/red-black-tree/)

## The real-world problem

An exchange keeps the **bid side of a stock's order book** as price levels sorted by price. Levels are created when a new bid price appears and removed when every order at that price is filled or cancelled, often in nearly sorted order. A plain BST would degrade into a long path; a red-black tree keeps every update **O(lg n)**.

![Input](docs/img/still_1.png)

## How it works

1. **Colour rules:** Root and nil leaves black, no red node with a red child, equal black count on every path.
2. **Insert:** Add a red leaf; if its parent is red, recolour (uncle red) or rotate (uncle black).
3. **Delete:** If a black node disappears, push the missing black up or fix it with at most 3 rotations.
4. **Rotations:** Local O(1) pointer changes that keep the in-order (price) order.

## Cost

| Measure | Value |
|---|---|
| Search / insert / delete | O(lg n) |
| Height | ≤ 2 lg(n + 1) |
| Rotations per insert | ≤ 2 |
| Rotations per delete | ≤ 3 |

Recolouring in case 1 (insert) or case 2 (delete) can climb O(lg n) levels, but rotations are bounded by a constant.

**Result on the data:** After 10 events the book holds 9.54 … 9.68 with best bid **RM9.68 × 80 lots**, height 2 and black-height 2, using **5 rotations**; the run hits insert cases 1, 2, 3 and all four delete cases.

## Run it

```bash
cd python && python red_black_tree.py && python -m unittest -v test_red_black_tree
cd java && javac RedBlackTree.java && java RedBlackTree ../data/bid_book.csv
```

## Interview questions

- **Why is the height of a red-black tree at most 2 lg(n + 1)?** A subtree rooted at x has at least 2^bh(x) − 1 internal nodes. Since no red node has a red child, at least half the nodes on any root-to-leaf path are black, so bh(root) ≥ h/2, giving n ≥ 2^(h/2) − 1.
- **Why insert the new node red rather than black?** A red node keeps every path's black count (rule 5) intact; only rule 4 (or rule 2 at the root) can break, and that is a local problem the fixup can repair.
- **What distinguishes insert cases 1, 2 and 3?** The colour of the uncle. Red uncle: recolour and move the problem up two levels. Black uncle: one rotation (case 3) or two (case 2 then case 3) finish the job.
- **What does 'doubly black' mean in RB-DELETE-FIXUP?** When a black node is removed or moved, node x carries an extra black so rule 5 still counts correctly. The four cases either move that extra black up the tree (case 2) or absorb it with rotations (cases 1, 3, 4).
- **Why use a sentinel T.nil instead of null?** It lets the code read colours and set parent pointers of leaves without special cases; RB-DELETE even relies on setting T.nil.p.
- **Red-black or AVL tree?** AVL trees are more strictly balanced (faster lookups), but red-black trees need fewer rotations on updates, which is why most library ordered maps use them.

## Where it is used

- Java TreeMap / TreeSet and C++ std::map / std::set (typical implementations)
- The Linux kernel's rbtree, used by the CFS process scheduler and for memory areas
- Ordered price levels in order-matching engines and other ordered in-memory indexes
