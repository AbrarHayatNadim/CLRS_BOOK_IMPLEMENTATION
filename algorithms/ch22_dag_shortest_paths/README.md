<!-- generated -->
# Shortest paths in a DAG: Critical path of a product launch (CLRS 4th ed., §22.2)

**Paradigm:** dynamic programming over a topological order · ▶ **Video:** [dag_shortest_paths.mp4](video/dag_shortest_paths.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/dag-shortest-paths/)

## The real-world problem

A bank plans to launch a new e-wallet feature: 10 tasks (requirements, backend, app UI, integration, a penetration test, regulator approval, UAT, marketing, go-live) between 7 milestones. Tasks run in parallel where they can. **What is the earliest launch day, and which chain of tasks fixes it?** That chain is the longest path, the **critical path**.

![Input](docs/img/still_1.png)

## How it works

1. **Topological sort:** Depth-first search orders the vertices so every edge goes forward.
2. **Initialise:** d(start) = 0, all other d = ∞ (INITIALIZE-SINGLE-SOURCE).
3. **One sweep:** Take vertices in that order and RELAX each outgoing edge once.
4. **Longest path:** Run on negated weights; the earliest day of a milestone is −d.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(V + E) |
| Topological sort | Θ(V + E) |
| Extra space | Θ(V) |

Each edge is relaxed exactly once. Negative weights are fine because a DAG has no cycles.

**Result on the data:** Critical path **S → R → B → I → A → L** (requirements, backend API, integrate backend, penetration test, go-live prep): launch on **day 29**. Regulator approval (20 days) has 7 days of slack.

## Run it

```bash
cd python && python dag_shortest_paths.py && python -m unittest -v test_dag_shortest_paths
cd java && javac DagShortestPaths.java && java DagShortestPaths ../data/project_tasks.csv
```

## Interview questions

- **Why is one pass enough?** In topological order, every edge into v is relaxed before v is processed, so when v's turn comes d(v) is already final; by the path-relaxation property each shortest path's edges are relaxed in order.
- **Why can you negate weights here but not in a general graph?** Negating makes cycles negative; in a DAG there are no cycles, so shortest paths stay well defined. In a general graph the longest simple path problem is NP-hard.
- **What is the running time and where does it come from?** Θ(V + E): the DFS topological sort is Θ(V + E), initialisation Θ(V), and each edge is relaxed once with O(1) work.
- **What is slack and how would you compute it?** Slack is how long a task can slip without moving the finish. Run a backward pass from the finish for the latest allowed time of each milestone; a task's slack is latest(v) − earliest(u) − duration. Critical tasks have zero slack.
- **What happens if the task graph has a cycle?** Then there is no valid schedule, since a task would depend on itself; the DFS finds a back edge and this implementation reports that the graph is not a DAG.

## Where it is used

- Critical-path scheduling of projects (PERT / CPM)
- Static timing analysis of digital circuits (longest signal path)
- Dynamic programming over DAG-shaped problems such as build pipelines and course prerequisites
