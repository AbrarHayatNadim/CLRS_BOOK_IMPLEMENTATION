<!-- generated -->
# Interval tree: Which meetings clash with a time slot? (CLRS 4th ed., §17.3)

**Paradigm:** augmented data structure · ▶ **Video:** [interval_tree.mp4](video/interval_tree.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/interval-tree/)

## The real-world problem

An office floor in Kuala Lumpur has 8 meetings booked across its rooms today. Before IT takes the network down for maintenance, or before a fire drill, the system must find **a meeting that overlaps the slot**, or prove there is none. An interval tree answers in **O(lg n)** instead of scanning every booking.

![Input](docs/img/still_1.png)

## How it works

1. **Key:** Each node holds one interval, keyed by its low endpoint (start time).
2. **Max field:** x.max = max(x.int.high, x.left.max, x.right.max): the latest end in the subtree.
3. **Search:** If the left child's max ≥ query.low, go left, else go right; stop at the first overlap.
4. **Maintenance:** Insert raises max on the way down, delete recomputes it on the way up, rotations fix two nodes.

## Cost

| Measure | Value |
|---|---|
| INTERVAL-SEARCH | O(lg n) |
| Insert / delete | O(lg n) |
| Report all k overlaps | O(min(n, k lg n)) |

Theorem 17.2: if the search goes right, the left subtree holds no overlap; if it goes left and finds none there, the right subtree holds none either.

**Result on the data:** Maintenance 12:50–13:10 clashes with **Lunch & learn 12:30–13:15** (3 nodes visited); 13:20–13:50 is **free** (4 nodes); the fire drill hits Credit committee and Client pitch; after Lunch & learn is cancelled the maintenance window is free.

## Run it

```bash
cd python && python interval_tree.py && python -m unittest -v test_interval_tree
cd java && javac IntervalTree.java && java IntervalTree ../data/bookings.csv
```

## Interview questions

- **Why is it safe to go right when x.left.max < i.low?** Every interval on the left ends before i starts, so none of them can overlap i.
- **Why is it safe to go left when x.left.max ≥ i.low, even if the answer might be on the right?** Some left interval ends at or after i.low. If it does not overlap i, it starts after i.high; every interval on the right starts even later, so nothing on the right overlaps either (Theorem 17.2).
- **How is max maintained in a rotation?** y takes x's old max because it now heads the same set of intervals; x's max is recomputed from its interval and its new children. Both O(1).
- **How would you report all overlapping intervals?** Recurse, pruning a subtree when its max < i.low and skipping the right subtree when x.low > i.high. This costs O(min(n, k lg n)) for k answers.
- **Closed or half-open intervals for meetings?** Meetings 10:00–11:00 and 11:00–12:00 should not clash, so a real calendar uses half-open intervals; only the overlap test changes (a < d and c < b).
- **Interval tree or segment tree?** An interval tree is dynamic (insert and delete in O(lg n)) and uses O(n) space. A segment tree suits a static set of intervals or fixed coordinates, answering stabbing queries in O(lg n + k).

## Where it is used

- Calendar and room-booking conflict checks
- Genome browsers and bioinformatics tools that query overlapping features on a chromosome
- Linux kernel memory management: interval trees (augmented red-black trees) over address ranges
