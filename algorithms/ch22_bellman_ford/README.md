<!-- generated -->
# Bellman-Ford algorithm: Spotting a currency-arbitrage loop (CLRS 4th ed., §22.1)

**Paradigm:** dynamic programming (edge relaxation) · ▶ **Video:** [bellman_ford.mp4](video/bellman_ford.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/bellman-ford/)

## The real-world problem

A treasury desk in Kuala Lumpur sees 11 FX quotes between MYR, USD, SGD, EUR, GBP and JPY. Is there a loop of trades that turns **1 ringgit into more than 1 ringgit**? With edge weight w = −ln(rate), such a loop is exactly a **negative-weight cycle**, which Bellman-Ford detects.

![Input](docs/img/still_1.png)

## How it works

1. **Initialise:** d(MYR) = 0, every other d = ∞, π = NIL (INITIALIZE-SINGLE-SOURCE).
2. **Relax all edges:** For each edge (u, v): if d(u) + w < d(v), lower d(v) and set v.π = u (RELAX).
3. **Repeat:** |V| − 1 passes are enough for any shortest path, which has at most |V| − 1 edges.
4. **Check:** If an edge can still relax, a negative cycle is reachable: return FALSE, and walk π to list it.

## Cost

| Measure | Value |
|---|---|
| Time | Θ(V E) |
| Extra space | Θ(V) |
| Early exit | stop when a pass changes nothing |

Works with negative edge weights. Returns FALSE exactly when a negative-weight cycle is reachable from the source.

**Result on the data:** Bellman-Ford from MYR finds a negative cycle: **MYR → USD → SGD → MYR**, weight −0.0025, product of rates **1.002534** (a 0.253% gain per loop).

## Run it

```bash
cd python && python bellman_ford.py && python -m unittest -v test_bellman_ford
cd java && javac BellmanFord.java && java BellmanFord ../data/fx_quotes.csv
```

## Interview questions

- **Why are |V| − 1 passes enough?** With no negative cycle, some shortest path to each vertex is simple and has at most |V| − 1 edges. Pass i relaxes the i-th edge of that path after the earlier ones, so by the path-relaxation property d(v) is final after |V| − 1 passes.
- **Why does the check pass detect a negative cycle?** If a negative cycle is reachable and no edge could relax, summing d(v_i) ≤ d(v_{i−1}) + w around the cycle would give 0 ≤ total weight, a contradiction. So some edge on it still relaxes (CLRS Lemma 22.3 / Theorem 22.4).
- **Why −ln(rate) for arbitrage?** Products become sums: a loop's rates multiply to more than 1 exactly when the sum of −ln(rate) around it is negative. Logs also keep numbers small; here we round them to integer millionths for exact, reproducible sums.
- **How do you list the cycle, not just detect it?** Relax once more, take a vertex that improved and follow π back |V| times: you are then on the cycle, and following π until you return lists it.
- **Why not use Dijkstra here?** Dijkstra finalises a vertex when it is extracted, assuming later edges cannot lower its distance; negative edges break that, and with negative cycles shortest paths are undefined.
- **Is the arbitrage real money?** Not necessarily: real quotes have bid/ask spreads, fees, limits and latency, and the rates here are illustrative. The model shows how a desk would screen quotes for loops before checking costs.

## Where it is used

- Distance-vector routing (RIP) in computer networks
- Detecting negative cycles, e.g. arbitrage opportunities in exchange-rate tables
- Solving systems of difference constraints (CLRS 22.4) and as the reweighting step of Johnson's all-pairs algorithm
