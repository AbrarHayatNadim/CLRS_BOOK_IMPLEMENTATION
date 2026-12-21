<!-- generated -->
# Dynamic tables (doubling and halving): A transfer buffer that grows and shrinks (CLRS 4th ed., §16.4)

**Paradigm:** amortized analysis; data structure · ▶ **Video:** [dynamic_table.mp4](video/dynamic_table.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/dynamic-table/)

## The real-world problem

A bank keeps its pending instant transfers in an array in memory. Transfers arrive through the morning and are settled later, so the array must **grow and shrink**. Every resize copies all items. Is the total work still linear?

![Input](docs/img/still_1.png)

## How it works

1. **TABLE-INSERT:** If the table is full, allocate twice the size and copy every item, then insert.
2. **TABLE-DELETE:** Remove the item; if α = num/size drops below 1/4, allocate half the size and copy.
3. **Potential:** Φ = 2·num − size when α ≥ 1/2, size/2 − num when α < 1/2. It is 0 just after a resize and pays for the next one.
4. **Bounds:** Amortized cost ≤ 3 per insert and ≤ 2 per delete, so n operations cost O(n).

## Cost

| Measure | Value |
|---|---|
| One TABLE-INSERT / DELETE, worst case | Θ(n) |
| n operations, total | O(n) |
| Amortized per operation | O(1) |
| Memory | size ≤ 4·num (non-empty) |

Halving at 1/2 instead of 1/4 would allow Θ(n) per operation for alternating inserts and deletes at the boundary.

**Result on the data:** 17 operations (9 inserts, 8 deletes) cost **36 units in total**, within the amortized bound 3·9 + 2·8 = 43, although one expansion alone cost 9. The table doubled 4 times (to a peak of 16 slots) and halved twice, ending at 4 slots for the one transfer left, T6.

## Run it

```bash
cd python && python dynamic_table.py && python -m unittest -v test_dynamic_table
cd java && javac DynamicTable.java && java DynamicTable ../data/transfers.csv
```

## Interview questions

- **Why is append O(1) amortized for a doubling array?** Copies happen at sizes 1, 2, 4, …, so n appends copy fewer than 2n items in total: O(n) overall.
- **Why not halve when the table is half empty?** Then inserting and deleting at the boundary would alternately double and halve the table, costing Θ(n) every time.
- **What potential function proves the bounds?** Φ = 2·num − size when α ≥ 1/2 and size/2 − num when α < 1/2. It is never negative and is 0 right after every resize.
- **What if you grow by a factor of 1.5 instead of 2?** Still O(1) amortized (with a larger constant) and less wasted memory; some real implementations use factors near 1.5.
- **Can a single operation still be slow?** Yes: one resize costs Θ(n). Real-time systems use incremental copying (de-amortization) to bound every operation.

## Where it is used

- Python lists, Java ArrayList and C++ std::vector growth
- Hash tables that rehash into a bigger table when the load factor gets too high
- Buffers and queues backed by arrays (for example Java ArrayDeque)
