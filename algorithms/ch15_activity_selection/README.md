<!-- generated -->
# Activity selection: Booking a hospital operating theatre (CLRS 4th ed., §15.1)

**Paradigm:** greedy · ▶ **Video:** [activity_selection.mp4](video/activity_selection.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/activity-selection/)

## The real-world problem

Ten surgeries request operating theatre OT-3 for tomorrow, each with a fixed start and finish time. The scheduler must book the **largest number of surgeries** so that no two overlap; a surgery may start the minute the previous one ends.

![Input](docs/img/still_1.png)

## How it works

1. **Sort:** Order the requests by finish time, earliest first.
2. **Choose:** Book the first one: it leaves the theatre free soonest.
3. **Skip overlaps:** Scan on; book the next request that starts after the last booking finishes.
4. **Recursive form:** RECURSIVE-ACTIVITY-SELECTOR solves the same subproblem S_k and makes the same choices.

## Cost

| Measure | Value |
|---|---|
| Selection (sorted input) | Θ(n) |
| With sorting | O(n lg n) |
| Extra space | Θ(1) besides the output |

Greedy-choice property: some optimal schedule contains the earliest-finishing activity (CLRS Theorem 15.1).

**Result on the data:** Booked R2 Appendectomy, R4 Cataract, R7 C-section, R8 Tonsillectomy and R9 Carpal tunnel: **5 of 10 surgeries** (315 theatre minutes), the maximum possible.

## Run it

```bash
cd python && python activity_selection.py && python -m unittest -v test_activity_selection
cd java && javac ActivitySelection.java && java ActivitySelection ../data/theatre_requests.csv
```

## Interview questions

- **Why sort by finish time and not by start time or by duration?** Earliest start can pick one long surgery that blocks many; shortest duration can pick one that overlaps two compatible ones. Earliest finish leaves the most room, and an exchange argument proves it optimal.
- **Sketch the proof of the greedy-choice property.** Take any optimal schedule and replace its earliest-finishing activity by a_m, the global earliest finisher. a_m ends no later, so it overlaps nothing else and the size is unchanged.
- **What if each surgery had a value and we wanted maximum total value?** Weighted interval scheduling: greedy fails; sort by finish time and use dynamic programming with binary search for the last compatible activity, O(n lg n).
- **What changes with several theatres?** Minimising the number of rooms to fit all requests is interval partitioning: sort by start and assign each to a free room using a min-heap of finish times.
- **How does the recursive version relate to the loop?** RECURSIVE-ACTIVITY-SELECTOR is tail recursive; GREEDY-ACTIVITY-SELECTOR is the same computation written as a loop, both Θ(n).

## Where it is used

- Booking a single shared room, theatre, court or machine
- Interval scheduling of jobs on one processor or one broadcast channel
- Choosing non-overlapping time slots in calendar and timetable tools
