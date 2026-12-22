<!-- generated -->
# Connected components with disjoint sets: Fraud rings from shared devices (CLRS 4th ed., §19.1)

**Paradigm:** graphs; union-find · ▶ **Video:** [connected_components.mp4](video/connected_components.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/connected-components/)

## The real-world problem

A bank's fraud team sees accounts log in from shared phones and laptops. Accounts linked by a shared device, **directly or through a chain**, may be controlled by the same ring. Group 9 accounts and flag groups of 3 or more.

![Input](docs/img/still_1.png)

## How it works

1. **MAKE-SET:** Start with every account in its own set.
2. **Scan edges:** For each shared device (u, v): if FIND-SET(u) ≠ FIND-SET(v), UNION(u, v).
3. **Skip cycles:** If both are already in one set, the edge adds no new connection.
4. **SAME-COMPONENT:** Two accounts are in the same ring exactly when their FIND-SETs agree.

## Cost

| Measure | Value |
|---|---|
| CONNECTED-COMPONENTS | O((V + E) α(V)) |
| SAME-COMPONENT | O(α(V)) amortized |
| Unions performed | V − (number of components) |
| Space | Θ(V) |

BFS or DFS find static components in Θ(V + E); disjoint sets win when edges keep arriving.

**Result on the data:** 7 shared-device links among 9 accounts give **4 components** after 5 unions: {A1, A2, A3}, {A4, A5, A8}, {A6, A7} and {A9}. **2 suspected rings** of 3 accounts. SAME-COMPONENT(A1, A3) is true; SAME-COMPONENT(A2, A8) is false.

## Run it

```bash
cd python && python connected_components.py && python -m unittest -v test_connected_components
cd java && javac ConnectedComponents.java && java ConnectedComponents ../data/device_logins.csv
```

## Interview questions

- **How many UNIONs does CONNECTED-COMPONENTS perform?** Exactly V minus the number of components: every union joins two different components into one.
- **When would you choose BFS or DFS instead?** For a static graph that you process once: Θ(V + E) with no extra structure. Disjoint sets win when edges arrive incrementally and queries interleave.
- **What is the total running time with a disjoint-set forest?** V MAKE-SETs, 2E FIND-SETs and at most V − 1 UNIONs: O((V + E) α(V)).
- **Why does a device shared by k accounts need only k − 1 edges?** A chain of k − 1 edges already connects all k accounts; extra pairs would only create cycles.
- **How does this relate to Kruskal's algorithm?** Kruskal runs the same loop on edges sorted by weight, keeping exactly the edges that cause a UNION.

## Where it is used

- Fraud and AML analytics: grouping accounts that share devices, cards, addresses or IP addresses
- Incremental connectivity in networks, such as which hosts can reach each other as links come up
- Connected-component labelling of pixels in image processing
