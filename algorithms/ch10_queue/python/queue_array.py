"""Queue (CLRS 4th ed., Section 10.1.3) applied to a real problem: a bank's
customer-support desk that serves tickets first come, first served, using a
fixed-size circular buffer.

The queue is an array Q[1..n] with indices head and tail (0-based here).
ENQUEUE writes at Q[tail] and advances tail; DEQUEUE reads Q[head] and
advances head; both wrap from the last slot back to the first. One slot is
always left empty, so the queue holds at most n - 1 items:
  empty  <=> head == tail
  full   <=> head == (tail + 1) mod n
ENQUEUE on a full queue is an overflow, DEQUEUE on an empty one an underflow.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional


class QueueOverflow(Exception):
    pass


class QueueUnderflow(Exception):
    pass


class Queue:
    """Circular array queue, as in CLRS Figure 10.2."""

    def __init__(self, n: int):
        if n < 2:
            raise ValueError("need at least 2 slots (one always stays empty)")
        self.Q: List = [None] * n
        self.head = 0                              # CLRS Q.head
        self.tail = 0                              # CLRS Q.tail: next free slot

    @property
    def n(self) -> int:
        return len(self.Q)

    def queue_empty(self) -> bool:
        return self.head == self.tail

    def queue_full(self) -> bool:
        return self.head == (self.tail + 1) % self.n

    def enqueue(self, x) -> None:                  # CLRS ENQUEUE(Q, x)
        if self.queue_full():
            raise QueueOverflow("overflow")
        self.Q[self.tail] = x
        self.tail = 0 if self.tail == self.n - 1 else self.tail + 1   # wrap around

    def dequeue(self):                             # CLRS DEQUEUE(Q)
        if self.queue_empty():
            raise QueueUnderflow("underflow")
        x = self.Q[self.head]
        self.Q[self.head] = None                   # clear the slot (tidier, not required)
        self.head = 0 if self.head == self.n - 1 else self.head + 1   # wrap around
        return x

    def __len__(self) -> int:
        return (self.tail - self.head) % self.n

    def items(self) -> List:
        """Front to back."""
        return [self.Q[(self.head + k) % self.n] for k in range(len(self))]


@dataclass
class DeskReport:
    served: List[str] = field(default_factory=list)
    rejected: List[str] = field(default_factory=list)
    idle_serves: int = 0
    waits: List[int] = field(default_factory=list)  # minutes from arrival to service

    @property
    def avg_wait(self) -> float:
        return sum(self.waits) / len(self.waits) if self.waits else 0.0


def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def run_desk(log: List[Dict[str, str]], slots: int, on_step: Optional[Callable] = None) -> (DeskReport, Queue):
    """Replay a desk log. on_step(event, row, queue, detail) is an optional hook;
    events: enqueue, overflow, dequeue, underflow."""
    q, rep = Queue(slots), DeskReport()
    for row in log:
        if row["op"] == "arrive":
            try:
                q.enqueue((row["ticket"], minutes(row["time"])))
                ev, detail = "enqueue", row["ticket"]
            except QueueOverflow:
                rep.rejected.append(row["ticket"])
                ev, detail = "overflow", row["ticket"]
        else:
            try:
                ticket, t0 = q.dequeue()
                rep.served.append(ticket)
                rep.waits.append(minutes(row["time"]) - t0)
                ev, detail = "dequeue", ticket
            except QueueUnderflow:
                rep.idle_serves += 1
                ev, detail = "underflow", None
        if on_step:
            on_step(ev, row, q, detail)
    return rep, q


def load(path: Path) -> List[Dict[str, str]]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


SLOTS = 6


def main() -> None:
    log = load(Path(__file__).resolve().parents[1] / "data" / "desk_log.csv")
    rep, q = run_desk(log, SLOTS)
    print("Served (FIFO):", ", ".join(rep.served))
    print("Rejected (queue full):", ", ".join(rep.rejected) or "none")
    print(f"Serve calls on an empty queue: {rep.idle_serves}")
    print(f"Average wait: {rep.avg_wait:.1f} min  Final head={q.head} tail={q.tail} (0-based, {SLOTS} slots)")


if __name__ == "__main__":
    main()
