<!-- generated -->
# Transitive closure: Who can approve whom in a finance team (CLRS 4th ed., §23.2)

**Paradigm:** dynamic programming (Boolean) · ▶ **Video:** [transitive_closure.mp4](video/transitive_closure.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/transitive-closure/)

## The real-world problem

A finance department lists only **direct approval rights** (the CFO approves the controller, the controller approves both managers, the managers cover for each other, each manager approves a clerk). Internal audit must know **who can approve whom through any chain**, and flag pairs who can approve each other.

![Input](docs/img/still_1.png)

## How it works

1. **Start:** T(0): 1 for every direct right and on the diagonal, 0 elsewhere.
2. **Round k:** t_ij becomes 1 if i reaches k and k reaches j: t_ij OR (t_ik AND t_kj).
3. **Bits, not numbers:** Same loops as Floyd-Warshall, with OR and AND instead of min and +.
4. **Read off:** Row i lists everyone i can approve; symmetric 1s flag mutual approval.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(n³) |
| Space | Θ(n²) bits |
| Per entry | one OR and one AND |

Faster in practice than Floyd-Warshall: single bits can be packed into machine words, so a row update is a word-wide OR. For sparse graphs, a BFS or DFS from every vertex takes O(V(V + E)).

**Result on the data:** 7 direct rights grow to **15 rights** (8 indirect, e.g. the CFO can approve both clerks); audit flag: **APM ↔ ARM can approve each other**.

## Run it

```bash
cd python && python transitive_closure.py && python -m unittest -v test_transitive_closure
cd java && javac TransitiveClosure.java && java TransitiveClosure ../data/approval_rights.csv
```

## Interview questions

- **How does transitive closure relate to Floyd-Warshall?** Same three loops and recurrence; replace min by OR and + by AND, and edge weights by 1 / 0.
- **Why is it often faster than running Floyd-Warshall with weights 1?** Bits pack into words, so each row update is a handful of word-wide ORs, and logical operations are cheaper than arithmetic.
- **How would you compute it for a sparse graph?** Run BFS or DFS from every vertex: O(V(V + E)), better than Θ(V³) when E is much smaller than V².
- **How do you find all mutual pairs, and what do they mean in graph terms?** T[i][j] = T[j][i] = 1 means i and j lie in the same strongly connected component (Section 20.5).
- **Why is updating T in place safe?** Round k never changes row k or column k (t_kk = 1), so the values the round reads are the ones it needs.

## Where it is used

- Access-control and role-hierarchy checks: which permissions a user inherits through a role graph
- Reachability queries in databases (recursive queries) and dependency graphs in build systems and package managers
- Compiler analyses such as call-graph reachability
