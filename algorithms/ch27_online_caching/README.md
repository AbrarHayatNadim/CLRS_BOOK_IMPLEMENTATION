<!-- generated -->
# Online caching (LRU, randomized marking): Which pages should a CDN edge cache keep? (CLRS 4th ed., §27.3)

**Paradigm:** online algorithm, randomized, competitive analysis · ▶ **Video:** [online_caching.mp4](video/online_caching.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/online-caching/)

## The real-world problem

A CDN edge node near Kuala Lumpur keeps **3 pages** of a bank's mobile web app; any other page must be fetched from the origin server. Requests arrive one at a time, so the cache cannot see the future. Compare **LRU** and **RANDOMIZED-MARKING** with the offline optimum on a trace where users cycle through 4 pages.

![Input](docs/img/still_1.png)

## How it works

1. **Mark on use:** Every requested page is marked as recently used in the current phase.
2. **New phase:** On a miss with all cached pages marked, unmark them all: a new phase starts.
3. **Random eviction:** Evict a uniformly random unmarked page, so no fixed pattern can always hit the wrong one.
4. **Compare:** LRU evicts the least recently used page; a cycle of k + 1 pages defeats it every time.

## Cost

| Measure | Value |
|---|---|
| Per request | O(k) here (O(1) with hashing and lists) |
| LRU competitive ratio | k (best possible for deterministic) |
| RANDOMIZED-MARKING | 2H_k = O(lg k) expected |

H_k = 1 + 1/2 + ... + 1/k; for k = 3, 2H_k = 11/3 ≈ 3.67. No randomized online algorithm can beat H_k.

**Result on the data:** On the 16-request cycle the optimum misses **8** times, LRU **16** (every request, ratio 2.0), RANDOMIZED-MARKING 12 with seed 2021 and **12.24 on average** over 1,000 seeds (ratio 1.53).

## Run it

```bash
cd python && python online_caching.py && python -m unittest -v test_online_caching
cd java && javac OnlineCaching.java && java OnlineCaching ../data/cdn_requests.json
```

## Interview questions

- **Why is LRU k-competitive?** Split the requests into phases of k distinct pages. LRU misses at most k times per phase, while the optimum misses at least once per phase boundary, so LRU ≤ k × OPT.
- **Can a deterministic algorithm do better than k?** No: an adversary always requests the one page among k + 1 that the algorithm just evicted, so it misses every time while the optimum misses only once every k requests.
- **What does randomisation buy?** The adversary cannot know which page was evicted. RANDOMIZED-MARKING's expected misses are at most 2H_k × OPT, i.e. O(lg k)-competitive.
- **Is LRU a marking algorithm?** Yes: LRU never evicts a page marked in the current phase, so it also has at most k misses per phase. RANDOMIZED-MARKING differs only by choosing among unmarked pages at random.
- **Why does the optimum help in practice?** It is the yardstick: the gap between LRU and furthest-in-future on real traces shows how much a smarter policy could save.

## Where it is used

- Web-browser, CDN and reverse-proxy caches (LRU and its variants are the default eviction policies)
- Operating-system page replacement (CLOCK, an approximation of LRU, is a marking-style algorithm)
- Database buffer pools and key-value caches such as Redis's approximated LRU
