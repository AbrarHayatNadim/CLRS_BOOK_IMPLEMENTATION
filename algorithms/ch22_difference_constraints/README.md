<!-- generated -->
# Difference constraints: Timing a bank's overnight batch jobs (CLRS 4th ed., §22.4)

**Paradigm:** reduction to shortest paths (Bellman-Ford) · ▶ **Video:** [difference_constraints.mp4](video/difference_constraints.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/difference-constraints/)

## The real-world problem

A bank's overnight batch runs 5 jobs: close ledger, interest accrual, reconciliation, backup and the regulatory report. Eight rules say how far apart their start times must be (e.g. accrual **at least 30 min after** ledger close, the report **within 120 min** of it). Find start times that satisfy every rule, or prove that none exist.

![Input](docs/img/still_1.png)

## How it works

1. **Constraint graph:** One vertex per job plus a source v0; rule x_j − x_i ≤ b is the edge v_i → v_j of weight b.
2. **Source edges:** v0 has a 0-weight edge to every job, so every job is reachable.
3. **Bellman-Ford:** Run from v0. A negative cycle means the rules contradict each other.
4. **Read off:** Otherwise x_i = d(v_i) satisfies every rule; add a constant to start at 22:00.

## Cost

| Measure | Value |
|---|---|
| Time | O(n² + n m) |
| Graph size | n + 1 vertices, n + m edges |
| Extra space | Θ(n + m) |

n variables, m constraints: Bellman-Ford's O(V E) with V = n + 1 and E = n + m.

**Result on the data:** Feasible. Bellman-Ford gives x = d: L −90, I −60, R −40, G 0, B −50. Shifted by +90 and started at 22:00: **L 22:00, I 22:30, B 22:40, R 22:50, G 23:30**; all 8 rules hold.

## Run it

```bash
cd python && python difference_constraints.py && python -m unittest -v test_difference_constraints
cd java && javac DifferenceConstraints.java && java DifferenceConstraints ../data/batch_constraints.csv
```

## Interview questions

- **Why does a shortest-path distance satisfy x_j − x_i ≤ b?** For every edge (v_i, v_j) the triangle inequality gives d(v_j) ≤ d(v_i) + w(v_i, v_j) = d(v_i) + b, which is exactly the constraint (CLRS Theorem 22.9).
- **Why does a negative cycle mean no solution exists?** Adding the constraints around the cycle makes every x cancel on the left, giving 0 ≤ (total weight) < 0, a contradiction.
- **Why add the extra vertex v0?** It reaches every variable, so Bellman-Ford from one source sees every constraint and every possible negative cycle, and it gives each x a finite value.
- **Why are all the values ≤ 0, and does that matter?** The 0-weight edges from v0 cap every distance at 0. It does not matter: adding the same constant to every x keeps every difference, so we shift to start at 22:00.
- **Is the solution special in any way?** Yes: among solutions with every x ≤ 0 it maximises the sum of the x's, and each x_i is as large as possible (a CLRS exercise in Section 22.4). For a schedule measured back from the last job, that means every job starts as late as possible.
- **What if a rule is 'exactly 15 minutes apart' or 'x ≥ 5'?** Equality is two constraints, x_j − x_i ≤ 15 and x_i − x_j ≤ −15. A bound on a single variable uses v0 as a variable fixed at 0: x ≤ 5 is the edge v0 → x of weight 5.

## Where it is used

- Scheduling with minimum and maximum separations (batch jobs, shifts, exam timetables)
- Timing analysis and retiming of synchronous circuits
- Temporal reasoning in planners (simple temporal networks) and layout compaction in VLSI design
