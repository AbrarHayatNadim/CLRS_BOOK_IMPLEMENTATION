<!-- generated -->
# Order-statistic tree: A live trading-challenge leaderboard (CLRS 4th ed., §17.1)

**Paradigm:** augmented data structure · ▶ **Video:** [order_statistic_tree.mp4](video/order_statistic_tree.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/order-statistic-tree/)

## The real-world problem

Eight university teams (Malaysia and Bangladesh) compete in a trading challenge. After every trade the screen must answer **who is k-th** (the top 6 reach the finals) and **what is team X's rank**. Re-sorting each time costs Θ(n lg n); an order-statistic tree answers both in **O(lg n)** and absorbs score updates in O(lg n) too.

![Input](docs/img/still_1.png)

## How it works

1. **Size field:** x.size = x.left.size + x.right.size + 1, with T.nil.size = 0.
2. **OS-SELECT:** r = left size + 1; go left if i < r, right with i − r if i > r, stop if equal.
3. **OS-RANK:** Climb to the root; each time you come up from a right child, add the left sibling's size + 1.
4. **Maintenance:** Insert adds 1 on the way down, delete subtracts on the way up, a rotation fixes 2 sizes in O(1).

## Cost

| Measure | Value |
|---|---|
| OS-SELECT / OS-RANK | O(lg n) |
| Insert / delete with sizes | O(lg n) |
| Extra space | one integer per node |

Theorem 17.1: any field computable from a node and its children can be maintained during red-black updates without changing their O(lg n) bound.

**Result on the data:** The last finals spot (6th) is **UTM +8.70%** and DU ranks **5th of 8**; after UKM posts +16.20% it jumps to **#1**, DU falls to #6 (now the last finals spot) and the top 3 are UKM, USM, NSU (2 rotations in total).

## Run it

```bash
cd python && python order_statistic_tree.py && python -m unittest -v test_order_statistic_tree
cd java && javac OrderStatisticTree.java && java OrderStatisticTree ../data/leaderboard.csv
```

## Interview questions

- **Why store subtree size rather than each node's rank?** A rank changes for many nodes when one key is inserted (Θ(n) updates). A size changes only on the insertion path, O(lg n) nodes.
- **How are sizes kept correct during a rotation?** Only the two rotated nodes change: y.size = x.size (y now heads the same set of nodes) and x.size = x.left.size + x.right.size + 1.
- **Walk through OS-RANK.** Start with r = x.left.size + 1. Climb to the root; whenever y is a right child, add y.p.left.size + 1, because the parent and its left subtree come first in order. The loop runs at most h times.
- **What does Theorem 17.1 say?** If a field f at x can be computed from x, x.left and x.right alone, it can be maintained in a red-black tree during insert and delete without changing the O(lg n) running time.
- **How do you handle ties in the leaderboard?** Make keys unique: here the key is (−return, team name), so equal returns break ties alphabetically and the tree has no duplicate keys.
- **Could you use a sorted array instead?** Select becomes O(1) and rank O(lg n) by binary search, but each score update shifts Θ(n) entries. The tree keeps every operation O(lg n).

## Where it is used

- Ranking and leaderboards (Redis sorted sets answer ZRANK with a rank-augmented skip list, the same idea)
- Order-statistics trees in competitive programming (GNU pb_ds tree_order_statistics_node_update)
- Running medians and percentiles over a changing data set
