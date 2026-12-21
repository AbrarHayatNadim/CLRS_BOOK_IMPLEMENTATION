<!-- generated -->
# Offline caching (furthest in future): Benchmarking a bank API's FX-rate cache (CLRS 4th ed., §15.4)

**Paradigm:** greedy · ▶ **Video:** [offline_caching.mp4](video/offline_caching.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/offline-caching/)

## The real-world problem

A bank's mobile-app API keeps **3 FX-rate tables** in memory; any other table costs a database read. From yesterday's recorded trace of 14 requests, compute the **fewest misses any eviction policy could achieve**, and compare it with the LRU policy the server actually runs.

![Input](docs/img/still_1.png)

## How it works

1. **Hit:** If the requested block is cached, nothing changes.
2. **Fill:** On a miss with a free slot, load the block.
3. **Look ahead:** On a miss with a full cache, find each cached block's next request.
4. **Evict:** Evict the one requested furthest away; a block never requested again goes first.

## Cost

| Measure | Value |
|---|---|
| Time | O(nk) |
| Next-request table | Θ(n) backward pass |
| Extra space | Θ(n + k) |

Needs the whole sequence in advance (offline); real caches use it as the benchmark for online policies such as LRU.

**Result on the data:** Furthest-in-future: **7 misses, 7 hits (50%)**, the optimum; LRU on the same trace: 13 misses, 1 hit (7.1%).

## Run it

```bash
cd python && python offline_caching.py && python -m unittest -v test_offline_caching
cd java && javac OfflineCaching.java && java OfflineCaching ../data/fx_requests.csv
```

## Interview questions

- **Why can't a real cache use furthest-in-future?** It needs to know future requests. Online caches only see the past, so it serves as the offline optimum to compare against.
- **Sketch why it is optimal.** CLRS proves optimal substructure and an exchange argument: if an optimal solution evicts a different block at the first decision, it can be modified to evict the furthest-in-future block without adding misses.
- **When does LRU do badly?** On a cyclic scan of k + 1 blocks it misses on every request, while furthest-in-future misses about once every k requests.
- **How do you find the next request quickly?** One backward pass builds next[i] for every position in Θ(n); keep each cached block's next request up to date, so each eviction scans k slots.
- **How does LRU compare to the optimum in theory?** LRU is k-competitive: it never misses more than about k times the optimum (Sleator and Tarjan), and no deterministic online policy does better in the worst case.

## Where it is used

- Belady's optimal policy as the benchmark in CPU-cache and page-replacement studies
- Measuring the headroom of web, CDN and database caches from recorded traces
- Register allocation and buffer management when the access sequence is known ahead
