<!-- generated -->
# Queue: A first-come, first-served support desk (CLRS 4th ed., §10.1)

**Paradigm:** data structure · ▶ **Video:** [queue_array.mp4](video/queue_array.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/queue-array/)

## The real-world problem

A bank's support desk must serve tickets **in arrival order** from a fixed-size buffer, turning customers away only when it is truly full. Replay one morning: 8 arrivals, 8 service calls, 6 slots.

![Input](docs/img/still_1.png)

## How it works

1. **ENQUEUE:** Q[tail] = x; tail moves one slot right, wrapping to the start.
2. **DEQUEUE:** x = Q[head]; head moves one slot right, wrapping.
3. **Empty / full:** Empty when head = tail; full when head = tail + 1 (mod n).
4. **One spare slot:** Keeping one slot empty tells full apart from empty.

## Cost

| Measure | Value |
|---|---|
| ENQUEUE / DEQUEUE | O(1) |
| Space | Θ(n) for n slots |
| Capacity | n − 1 items |

Nothing is ever shifted: only head and tail move. A count field would allow all n slots to be used.

**Result on the data:** Served **T101, T102, T103, T104, T105, T106, T108** in order; **T107 rejected** when full; 1 empty-queue call; **average wait 9.4 min**.

## Run it

```bash
cd python && python queue_array.py && python -m unittest -v test_queue_array
cd java && javac TicketQueue.java && java TicketQueue ../data/desk_log.csv
```

## Interview questions

- **Why can the queue hold only n − 1 items?** If all n slots were used, head = tail would mean both full and empty. Leaving one slot empty keeps the two states distinct; a separate count avoids this.
- **How do you detect full and empty?** Empty: head = tail. Full: head = (tail + 1) mod n.
- **Why not shift items left after each dequeue?** Shifting costs Θ(n) per dequeue; wrapping the indices keeps it O(1).
- **How would you make the queue unbounded?** Use a linked list, or a dynamic array that doubles and copies the items in order when full (O(1) amortized).
- **Where do circular buffers appear in systems?** Network card rings, audio and keyboard buffers, logging, and lock-free producer-consumer queues.

## Where it is used

- Network and device I/O ring buffers (NIC rings, keyboard buffers)
- Producer-consumer task queues and message queues
- Breadth-first search (Section 20.2) and call-centre or ticket systems
