<!-- generated -->
# Depth-first search: Finding circular imports between modules (CLRS 4th ed., §20.3)

**Paradigm:** graph traversal · ▶ **Video:** [dfs.mp4](video/dfs.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/dfs/)

## The real-world problem

A payment-reconciliation service has 9 Python modules. If module A imports B and B (directly or indirectly) imports A, start-up can fail with a half-initialised module. Find **every circular import** before the next release.

![Input](docs/img/still_1.png)

## How it works

1. **Discover:** Entering a vertex stamps d and marks it gray (open, on the recursion stack).
2. **Explore:** Each edge to a white vertex is a tree edge: recurse into it.
3. **Classify:** Gray target: back edge (cycle). Black target: forward if discovered later, else cross.
4. **Finish:** When every edge is explored, stamp f and mark the vertex black.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(V + E) |
| Extra space | O(V) (recursion stack) |

Every vertex is visited once and every adjacency list scanned once. In an undirected graph only tree and back edges occur.

**Result on the data:** Times d/f: app 1/16, api 2/13, auth 3/8, utils 4/7, config 5/6, db 9/12, models 10/11, report 14/15, scheduler 17/18. Edges: **7 tree, 2 back, 1 forward, 3 cross**. Circular imports: **auth → utils → config → auth** and **db → models → db**.

## Run it

```bash
cd python && python dfs.py && python -m unittest -v test_dfs
cd java && javac DepthFirstSearch.java && java DepthFirstSearch ../data/imports.csv
```

## Interview questions

- **Why does a back edge mean a cycle, and why is the converse true?** A back edge (u, v) goes to a gray ancestor v, and the tree path v ⇝ u plus (u, v) is a cycle. Conversely, if there is a cycle, let v be its first vertex discovered; by the white-path theorem the cycle's predecessor u of v becomes a descendant of v, so (u, v) is explored while v is gray: a back edge.
- **State the parenthesis theorem.** For any two vertices, the intervals [u.d, u.f] and [v.d, v.f] are either disjoint or one contains the other; containment happens exactly when one is a descendant of the other in the DFS forest.
- **How do you tell forward from cross edges?** Both lead to a black vertex. If u.d < v.d then v was discovered after u inside u's subtree, so it is forward; otherwise v finished before u was discovered, so it is cross.
- **Why can an undirected graph have only tree and back edges?** An undirected edge is first explored from whichever endpoint is discovered first, while the other endpoint is white (tree) or gray (back); it can never point to a black vertex that is not an ancestor.
- **What is the risk of recursive DFS on a big graph?** Stack depth up to V can overflow the call stack (Python's default limit is 1000). Use an explicit stack of (vertex, next-neighbour index) to keep exactly the same d/f times.
- **Is the set of edge classes unique?** No: it depends on the vertex order of the outer loop and on adjacency-list order, which is why both implementations fix the file order. Whether a back edge exists does not depend on order.

## Where it is used

- Cycle detection in import, build and spreadsheet-formula dependency graphs
- The core of topological sort and strongly connected components
- Maze solving, backtracking search, and finding bridges and articulation points
