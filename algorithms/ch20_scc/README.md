<!-- generated -->
# Strongly connected components: Spotting circular payments between accounts (CLRS 4th ed., §20.5)

**Paradigm:** graph traversal (two DFS passes) · ▶ **Video:** [scc.mp4](video/scc.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/scc/)

## The real-world problem

An AML analyst has 12 payments among 9 anonymised bank accounts. Funds that travel round a loop and return to their origin are a classic layering signal. Find every **group of accounts that can all reach each other through payments**, and how much money circulated inside each group.

![Input](docs/img/still_1.png)

## How it works

1. **Pass 1:** Run DFS on G to get a finish time for every account.
2. **Transpose:** Reverse every payment; SCCs stay the same.
3. **Pass 2:** Run DFS on Gᵀ, picking roots in decreasing finish time.
4. **Read off:** Each tree of the second forest is exactly one SCC.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(V + E) |
| Extra space | Θ(V + E) for Gᵀ |

Two DFS passes plus building the transpose, all linear. SCCs are produced in topological order of the component graph.

**Result on the data:** Components: {A, C, B} | {D, F, E} | {G, H} | {I}. Flagged: **A, B, C (RM 142,500 cycled)**, **D, E, F (RM 87,500)** and **G, H (RM 17,800)**; account I only receives.

## Run it

```bash
cd python && python scc.py && python -m unittest -v test_scc
cd java && javac StronglyConnectedComponents.java && java StronglyConnectedComponents ../data/payments.csv
```

## Interview questions

- **Why must the second pass use decreasing finish time?** The SCC with the latest finish time is a source in the component graph of G, so a sink in Gᵀ. A DFS on Gᵀ started there cannot leave its component. Later roots can only reach components that are already visited, so each tree stays inside one SCC (CLRS Lemma 20.14 and Corollary 20.15).
- **Why does transposing not change the SCCs?** u and v are mutually reachable in G exactly when they are mutually reachable in Gᵀ, since every path just runs backwards.
- **What would go wrong with only one DFS?** One DFS tree can span several SCCs: here pass 1's first tree from D covers D, E, F, G, H and I, which are four different components. Finish times alone don't tell you where one component ends.
- **What alternatives exist?** Tarjan's algorithm finds SCCs in one DFS using low-link values and a stack; Kosaraju's (this one) is simpler to prove. Both are Θ(V + E).
- **In AML, is a strongly connected group proof of laundering?** No. It is a signal for review: legitimate businesses also pay each other in loops. Analysts add amounts, timing (money returning within days) and account profiles before raising a suspicious transaction report.

## Where it is used

- Detecting circular fund flows and collusive rings in transaction graphs (AML, fraud)
- Finding mutually recursive modules and condensing a dependency graph into a DAG
- Solving 2-SAT and analysing web or social graphs (the 'bow-tie' structure of the web)
