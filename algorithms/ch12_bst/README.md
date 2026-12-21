<!-- generated -->
# Binary search tree: An FX desk's rate board by currency code (CLRS 4th ed., §12.2–12.3)

**Paradigm:** data structure (trees) · ▶ **Video:** [bst.mp4](video/bst.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/bst/)

## The real-world problem

A Kuala Lumpur FX desk quotes about ten currencies against the ringgit. Dealers **look up** a code, **page** through the board in alphabetical order, and the desk **adds and drops** codes during the day. A binary search tree keeps the codes sorted while all of this happens.

![Input](docs/img/still_1.png)

## How it works

1. **BST property:** Every key in a node's left subtree is ≤ the node, every key in its right subtree is ≥ it.
2. **Search and insert:** Walk down one path, going left or right at each comparison.
3. **Successor:** Leftmost node of the right subtree, or the first ancestor reached from a left child.
4. **Delete:** TRANSPLANT a child into place; with two children, the successor replaces the node.

## Cost

| Measure | Value |
|---|---|
| Search / insert / delete | O(h) |
| Minimum / successor | O(h) |
| Height h | Θ(lg n) to Θ(n) |
| Random insertion order | expected height O(lg n) |

h depends on insertion order: sorted arrivals give a path (h = n − 1). Red-black trees (Ch 13) guarantee h = O(lg n).

**Result on the data:** Board AUD … USD with height 4; IDR found in **5 comparisons**, CHF missing after 4; successor(JPY) = **KRW**; after dropping JPY and KRW the new root is **SGD** and the height falls to 3.

## Run it

```bash
cd python && python bst.py && python -m unittest -v test_bst
cd java && javac BinarySearchTree.java && java BinarySearchTree ../data/fx_rates.csv
```

## Interview questions

- **Why is every BST operation O(h) rather than O(lg n)?** Each one follows a single root-to-leaf path. The height is lg n only if the tree is balanced; sorted insertions give a path of height n − 1.
- **How does TREE-SUCCESSOR work when x has no right child?** Climb parent pointers until you come up from a left child; that ancestor is the smallest key larger than x. If you reach the root from the right, x is the maximum.
- **In TREE-DELETE with two children, why use the successor?** The successor is the smallest key in the right subtree, so it is larger than everything on the left and smaller than everything else on the right; it also has no left child, so removing it from its old spot is easy.
- **What does TRANSPLANT do, and what doesn't it do?** It makes v take u's place under u's parent and sets v.p. It does not update v.left or v.right; TREE-DELETE does that itself.
- **What is the expected height of a randomly built BST?** O(lg n) (CLRS Section 12.4), but adversarial or sorted input can still produce height n − 1, which is why balanced trees exist.
- **BST or hash table for the rate board?** A hash table gives O(1) expected lookup but no order. The BST supports sorted listing, min, successor and range queries.

## Where it is used

- Ordered maps and sets (the unbalanced base of Java's TreeMap and C++ std::map, which add red-black balancing)
- Database and file-system indexes (as the idea behind B-trees)
- Symbol tables in compilers and interpreters
