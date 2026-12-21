<!-- generated -->
# Doubly linked list with sentinel: An LRU cache of FX quotes (CLRS 4th ed., §10.2)

**Paradigm:** data structure · ▶ **Video:** [linked_list.mp4](video/linked_list.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/linked-list/)

## The real-world problem

A remittance app shows live FX quotes, but each upstream call is slow. It keeps the **4 most recently used** currency pairs and evicts the least recently used. The recency order is a doubly linked list with a sentinel.

![Input](docs/img/still_1.png)

## How it works

1. **LIST-SEARCH:** Walk from nil.next until the key or nil: Θ(n).
2. **LIST-PREPEND:** Link x between nil and the old front: O(1).
3. **LIST-DELETE:** x.prev.next = x.next; x.next.prev = x.prev: O(1).
4. **LRU:** Hit: delete + prepend. Miss when full: delete nil.prev, then prepend.

## Cost

| Measure | Value |
|---|---|
| LIST-SEARCH | Θ(n) |
| LIST-PREPEND / LIST-INSERT | O(1) |
| LIST-DELETE (given x) | O(1) |

Real LRU caches add a hash map from key to node, making every operation O(1).

**Result on the data:** **4 hits, 6 misses**; evicted SGD/MYR and USD/MYR; final order EUR/MYR, BDT/MYR, SGD/MYR, GBP/MYR (**27 search probes**).

## Run it

```bash
cd python && python linked_list.py && python -m unittest -v test_linked_list
cd java && javac LruList.java && java LruList ../data/quote_requests.csv
```

## Interview questions

- **What does the sentinel buy you?** nil.next and nil.prev always exist, so LIST-DELETE and LIST-PREPEND need no checks for head, tail or empty list; code is shorter and less error-prone.
- **Why doubly and not singly linked?** To delete a node in O(1) you must reach its predecessor; with prev pointers you have it, with a singly linked list you must search for it.
- **How would you make this LRU cache O(1) per request?** Keep a hash map from key to node: lookup is O(1) expected, then move-to-front and evict are O(1) list operations.
- **What is the cost of a sentinel?** One extra node per list; with many tiny lists that memory can matter, as CLRS notes.
- **How do you reverse a doubly linked list?** Swap next and prev in every node, including the sentinel: Θ(n) time, O(1) space.

## Where it is used

- LRU caches (e.g. Java LinkedHashMap in access order, OS page caches)
- Browser back/forward history and editor undo lists
- Free lists in memory allocators and the Linux kernel's list_head
