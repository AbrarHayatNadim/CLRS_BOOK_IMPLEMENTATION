<!-- generated -->
# Hashing with chaining: Customer lookup by email (CLRS 4th ed., §11.2)

**Paradigm:** data structure (hashing) · ▶ **Video:** [chaining.mp4](video/chaining.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/chaining/)

## The real-world problem

A bank's customer directory must find a record from an **email address** at sign-in. Emails come from a huge universe, so they are converted to integers and hashed into a **7-slot table**; customers whose emails collide share a linked list.

![Input](docs/img/still_1.png)

## How it works

1. **Hash:** Turn the email into an integer k and compute h(k) = k mod m.
2. **Insert:** Put the record at the head of list T[h(k)]: O(1).
3. **Search:** Walk only list T[h(k)], comparing keys.
4. **Delete:** Unlink the record from its doubly linked list: O(1).

## Cost

| Measure | Value |
|---|---|
| Insert | O(1) worst case |
| Search (expected) | Θ(1 + α) |
| Search (worst case) | Θ(n) |
| Delete | O(1) given the element |

α = n/m is the load factor. Expected bounds assume independent uniform hashing; keep m proportional to n and every operation is O(1) on average.

**Result on the data:** 9 customers in 7 slots, chain lengths 1 0 2 1 1 2 2, **load factor 1.29**; 10 added, 1 find hit, 1 miss, 1 deleted, 1 delete of a missing email, **10 key comparisons** in total.

## Run it

```bash
cd python && python chaining.py && python -m unittest -v test_chaining
cd java && javac Chaining.java && java Chaining ../data/customers.csv
```

## Interview questions

- **What is the expected cost of a search with chaining?** Θ(1 + α) for both successful and unsuccessful searches under independent uniform hashing: 1 for computing the hash and reaching the slot, α for the expected chain length.
- **Why insert at the head of the list?** It is O(1) regardless of chain length. It assumes the key is not already present; otherwise search first.
- **Why a doubly linked list?** So CHAINED-HASH-DELETE can unlink an element in O(1) given a pointer to it. With a singly linked list you would have to find its predecessor, which costs as much as a search.
- **What is the worst case and when does it happen?** Θ(n), when all keys hash to the same slot, e.g. with a poor hash function or adversarial keys; universal hashing makes this unlikely for any fixed input.
- **How do you keep operations O(1) as data grows?** Keep α bounded by growing the table (for example doubling m and rehashing) when n/m passes a threshold; the rehash cost is amortised O(1) per insertion.
- **How did you turn emails into integers?** Treat the ASCII string as a radix-128 number, reducing mod the prime 2^31 − 1 as you go, so the value fits in a long and is identical in Python and Java.

## Where it is used

- Java's HashMap (chains per bucket, converted to balanced trees when a bucket gets long)
- Symbol and lookup tables in interpreters and databases (e.g. hash joins)
- Caches and session stores keyed by IDs or tokens
