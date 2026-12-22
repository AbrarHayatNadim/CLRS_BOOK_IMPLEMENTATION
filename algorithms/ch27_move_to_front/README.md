<!-- generated -->
# Move-to-front self-organising list: Ordering a banking app's saved payees (CLRS 4th ed., §27.2)

**Paradigm:** online algorithm, amortized competitive analysis · ▶ **Video:** [move_to_front.mp4](video/move_to_front.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/move-to-front/)

## The real-world problem

A mobile-banking app shows a customer's **5 saved payees** in a list; reaching the payee at position i costs i (rows scrolled), and reordering costs 1 per adjacent swap. The app cannot know next month's transfers. Does **MOVE-TO-FRONT** keep the cost close to the best schedule chosen with hindsight?

![Input](docs/img/still_1.png)

## How it works

1. **Search:** Scan from the top until the requested payee is found at position i.
2. **Move:** Move it to the front with i − 1 adjacent swaps.
3. **Adapt:** Recently used payees stay near the top; bursts of repeated use become cheap.
4. **Guarantee:** Potential Φ = 2 × inversions against OPT's list proves cost ≤ 4 × OPT.

## Cost

| Measure | Value |
|---|---|
| Per request | Θ(i) for an item at position i |
| Competitive ratio | 4 (CLRS 27.2) |
| Offline optimum | NP-hard in general; exact DP over n! orders here |

With free moves of the accessed item (the Sleator–Tarjan model) MTF is 2-competitive. Here MTF also pays for its swaps.

**Result on the data:** MOVE-TO-FRONT costs **36** (24 rows scrolled + 12 swaps) against 51 for the fixed list, 27 for the best fixed list with hindsight and **24 for the offline optimum**: ratio 1.5, well inside the guarantee of 4.

## Run it

```bash
cd python && python move_to_front.py && python -m unittest -v test_move_to_front
cd java && javac MoveToFront.java && java MoveToFront ../data/payees.json
```

## Interview questions

- **Why not just sort by frequency?** Frequencies must be counted and change over time; MTF adapts to recent bursts at no bookkeeping cost, and frequency ordering has no constant competitive ratio against a dynamic optimum.
- **Sketch the 4-competitive proof.** Let Φ = 2 × (inversions between MTF's list and OPT's). When MTF moves x from position i to the front, the inversions it creates are at most those involving elements ahead of x in OPT's list; amortized cost ≤ 4 × (OPT's access + OPT's swaps).
- **What does OPT do differently here?** Knowing the future, it puts Family and TNB on top before the first transfer and moves Car loan up only just before its burst.
- **Why is the offline optimum hard?** Computing it is NP-hard in general (Ambühl, 2000); here the DP over all 5! = 120 orders is exact and fast.
- **Is there a lower bound for online algorithms?** Yes: any deterministic online list algorithm has competitive ratio at least about 2, so MTF is within a constant factor of the best possible.

## Where it is used

- Recently used lists: contacts, payees, files and commands in user interfaces
- Move-to-front transform in data compression (bzip2 applies it after the Burrows–Wheeler transform)
- Self-adjusting hash-table chains and caches that keep hot keys near the head
