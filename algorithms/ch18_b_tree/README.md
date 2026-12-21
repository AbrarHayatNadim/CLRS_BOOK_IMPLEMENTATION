<!-- generated -->
# B-tree: A disk-based account index (CLRS 4th ed., §18.1–18.2)

**Paradigm:** data structure; external memory · ▶ **Video:** [b_tree.mp4](video/b_tree.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/b-tree/)

## The real-world problem

A bank's core system must find any account by its number. The index is too large for memory and lives on disk, where **each page read is slow**. A binary search tree would read about lg n pages; a **B-tree** stores many keys per page and reads only about log<sub>t</sub> n.

![Input](docs/img/still_1.png)

## How it works

1. **Search:** In each page, find the first key ≥ k; stop if equal, else read the child between the bounding keys.
2. **Split child:** A full page (2t − 1 keys) splits into two pages of t − 1 keys; its median moves up to the parent.
3. **Split root:** If the root is full, a new root is created first: the only way the tree grows taller.
4. **One pass:** Because full pages are split before entering them, the insert never has to walk back up.

## Cost

| Measure | Value |
|---|---|
| Height | ≤ log_t((n + 1)/2) |
| Search: disk reads | O(log_t n) |
| Search: CPU time | O(t log_t n) |
| Insert: disk accesses | O(log_t n) |
| Insert: CPU time | O(t log_t n) |

t = 2 here so splits are visible; real indexes use t in the hundreds so that one node fills a disk page.

**Result on the data:** 12 accounts stored in **8 pages of height 2** (root 5021). Building took 5 splits, 12 page reads and 28 page writes. Looking up account 5590 read **3 pages**; the missing account 4000 was ruled out after 3 pages.

## Run it

```bash
cd python && python b_tree.py && python -m unittest -v test_b_tree
cd java && javac BTree.java && java BTree ../data/accounts.csv
```

## Interview questions

- **Why not use a red-black tree on disk?** Its height is about lg n, so each lookup reads about lg n pages. A B-tree with t in the hundreds needs only 3 or 4 reads for millions of keys.
- **Why must every non-root node have at least t − 1 keys?** It guarantees fan-out at least t, which bounds the height by log_t((n + 1)/2) (CLRS Theorem 18.1).
- **Why split full nodes on the way down?** So the parent always has room for a median that moves up; the insert finishes in one downward pass without backtracking.
- **How does a B-tree get taller?** Only by splitting the root: a new root with one key is created above it, so every leaf gets one level deeper at the same time.
- **What is a B+-tree and why do databases prefer it?** All records live in the leaves, which are linked; internal nodes hold only keys, giving higher fan-out and fast range scans.

## Where it is used

- Relational database indexes (MySQL InnoDB, PostgreSQL and SQLite use B-tree or B+-tree indexes)
- File systems such as NTFS, HFS+, Btrfs and ext4's directory index (B-tree family)
- Key-value stores and embedded databases that keep sorted keys on disk or SSD
