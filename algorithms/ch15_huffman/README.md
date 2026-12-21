<!-- generated -->
# Huffman codes: Compressing a payment gateway's status log (CLRS 4th ed., §15.3)

**Paradigm:** greedy · ▶ **Video:** [huffman.mp4](video/huffman.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/huffman/)

## The real-world problem

A payment gateway writes a status for every message: approved, declined, pending, reversed, timeout, fraud hold or chargeback. A fixed-length code spends **3 bits** on each, yet 52 of every 100 messages are simply *approved*. Build the shortest prefix code for this column.

![Input](docs/img/still_1.png)

## How it works

1. **Queue:** Put every symbol in a min-priority queue keyed on frequency.
2. **Merge:** Extract the two smallest trees; make them children of a new node with the summed frequency.
3. **Repeat:** Insert the new tree; after n − 1 merges one tree remains.
4. **Read codes:** Left edge = 0, right edge = 1; a symbol's path from the root is its code.

## Cost

| Measure | Value |
|---|---|
| Time (binary heap) | O(n lg n) |
| Merges | n − 1 |
| Extra space | Θ(n) |

Ties broken by (frequency, sequence number); first extracted goes left. Optimal among all prefix codes (CLRS Lemmas 15.2 and 15.3).

**Result on the data:** Codes A=1, P=000, T=001, D=010, R=0110, C=01110, F=01111: **218 bits instead of 300** per 100 messages, saving 27.3%.

## Run it

```bash
cd python && python huffman.py && python -m unittest -v test_huffman
cd java && javac Huffman.java && java Huffman ../data/gateway_status.csv
```

## Interview questions

- **Why is merging the two least frequent symbols safe?** CLRS Lemma 15.2: some optimal tree has the two rarest symbols as sibling leaves at maximum depth; swapping them there never increases the cost.
- **What is the running time and what dominates it?** n − 1 iterations, each with two EXTRACT-MIN and one INSERT on a binary heap: O(n lg n). With symbols pre-sorted, two queues give O(n).
- **Why must the code be prefix-free?** The decoder reads bits left to right and stops at a leaf; without the prefix property a bit string could decode in more than one way.
- **Is the Huffman tree unique?** No: ties give different trees with the same optimal cost. That is why encoder and decoder must share the tie rule or transmit the code lengths (as DEFLATE does with canonical codes).
- **When does Huffman coding do poorly?** When one symbol has probability near 1 it still costs at least 1 bit; arithmetic or ANS coding can approach the entropy more closely.

## Where it is used

- The entropy-coding stage of DEFLATE (ZIP, gzip, PNG)
- Baseline JPEG and MP3 compress their coefficients with Huffman tables
- HTTP/2 HPACK header compression uses a fixed Huffman code
