<!-- generated -->
# Direct-address table: Bus seat bookings by seat number (CLRS 4th ed., §11.1)

**Paradigm:** data structure (hashing) · ▶ **Video:** [direct_address.mp4](video/direct_address.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/direct-address/)

## The real-world problem

A 12-seat express bus from Kuala Lumpur to Penang takes **book, cancel and find** requests by seat number. Because seat numbers form a tiny universe (1–12), the table can give every seat its own slot and answer each request in **constant time**.

![Input](docs/img/still_1.png)

## How it works

1. **Allocate:** Make array T with one slot for every key in the universe U.
2. **Insert:** Write element x into T[x.key].
3. **Search:** Read T[k]: an element, or NIL if absent.
4. **Delete:** Set T[x.key] back to NIL.

## Cost

| Measure | Value |
|---|---|
| Search | Θ(1) worst case |
| Insert | Θ(1) worst case |
| Delete | Θ(1) worst case |
| Space | Θ(|U|) |

Space depends on the universe size, not on how many keys are stored: wasteful when U is large and sparse.

**Result on the data:** Seats taken: 1=BK104, 3=BK106, 7=BK101, 8=BK107, 12=BK103. **6 booked, 1 double booking rejected, 1 cancelled, 1 empty-seat cancel; 11 requests in 18 slot accesses**.

## Run it

```bash
cd python && python direct_address.py && python -m unittest -v test_direct_address
cd java && javac DirectAddress.java && java DirectAddress ../data/bookings.csv
```

## Interview questions

- **Why are direct-address operations Θ(1) in the worst case?** Each operation touches exactly one array slot, T[k], computed directly from the key; there are no collisions to resolve.
- **When is a direct-address table a bad idea?** When the universe U is large compared with the number of keys actually stored: the table needs Θ(|U|) space, most of it empty (e.g. 64-bit account numbers).
- **How do you store satellite data?** Either store a pointer to the object in T[k], or store the object itself in the slot; then you need a way to mark an empty slot.
- **What if two elements have the same key?** A direct-address table assumes distinct keys; with duplicates each slot would need a list, which is the step towards chaining.
- **How does this relate to hashing?** Hashing replaces the index k with h(k) so a table of size m much smaller than |U| can be used; the price is collisions and Θ(1) only on average.

## Where it is used

- Seat, locker and room maps indexed by number
- Lookup tables indexed by a byte or character code (e.g. ASCII tables)
- Bitmaps and boolean arrays over small integer ranges (e.g. sieve of Eratosthenes)
