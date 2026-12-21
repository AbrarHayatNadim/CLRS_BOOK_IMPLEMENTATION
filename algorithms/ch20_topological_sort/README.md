<!-- generated -->
# Topological sort: Ordering a bank's nightly ETL jobs (CLRS 4th ed., §20.4)

**Paradigm:** graph traversal (DFS) · ▶ **Video:** [topological_sort.mp4](video/topological_sort.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/topological-sort/)

## The real-world problem

A bank's nightly batch has 9 ETL jobs: extracts from core banking and cards, FX rates, cleaning, general-ledger posting, risk scoring, AML screening, the MIS report and a dashboard. Each job needs the output of others. Find **a run order in which every job starts after all of its inputs are ready**.

![Input](docs/img/still_1.png)

## How it works

1. **DFS:** Run depth-first search over the dependency graph.
2. **Finish:** A job finishes only after every job downstream of it has finished.
3. **Prepend:** Insert each finished job at the front of a linked list.
4. **Read off:** The list is in decreasing finish time: every edge points forward.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(V + E) |
| Extra space | O(V) |

DFS is Θ(V + E) and each insertion at the front of the list is O(1). A DAG can have many valid orders; this one depends on the adjacency order.

**Result on the data:** Run order: **fx_rates, card_ext, core_ext, clean_txn, aml, risk, gl_post, mis_rpt, dashboard** (finish times 18, 16, 14, 13, 12, 10, 8, 7, 6).

## Run it

```bash
cd python && python topological_sort.py && python -m unittest -v test_topological_sort
cd java && javac TopologicalSort.java && java TopologicalSort ../data/etl_jobs.csv
```

## Interview questions

- **Why does decreasing finish time give a valid order?** For any edge (u, v) in a DAG, when (u, v) is explored v cannot be gray (that would be a back edge, so a cycle). If v is white it becomes u's descendant and finishes first; if v is black it has already finished. Either way v.f < u.f (CLRS Theorem 20.12).
- **Is the topological order unique?** Only when the order is forced, i.e. there is a Hamiltonian path through consecutive vertices. Here fx_rates, card_ext and core_ext could run in any order; DFS picks one depending on vertex and adjacency order.
- **What is the alternative to DFS?** Kahn's algorithm: repeatedly remove a vertex with in-degree 0. It is also Θ(V + E), it naturally detects cycles (vertices left over), and it exposes which jobs can run in parallel at each step.
- **How do you find the minimum makespan if jobs have durations?** Compute longest paths in the DAG in topological order (critical-path method, CLRS 22.2 DAG shortest paths with negated weights). The longest path is the earliest the batch can finish with unlimited parallelism.
- **What happens on a graph with a cycle?** The CLRS procedure assumes a DAG and would silently return an order that violates the back edge. Our implementation raises an error when DFS meets a gray vertex, which is exactly when a cycle exists.

## Where it is used

- Build systems and package managers (make, Bazel, pip/npm dependency resolution)
- Workflow schedulers such as Apache Airflow running DAGs of tasks
- Spreadsheet recalculation and course-prerequisite planning
