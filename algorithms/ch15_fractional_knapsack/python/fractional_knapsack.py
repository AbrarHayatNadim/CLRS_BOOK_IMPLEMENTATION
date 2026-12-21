"""Fractional knapsack (CLRS 4th ed., Section 15.2) applied to a real problem:
loading a coastal barge with divisible bulk commodities to maximise cargo value.

Item i has weight w_i and value v_i, and any fraction of it may be taken.
Greedy strategy (CLRS 15.2): compute the value per unit weight v_i / w_i,
sort by it, largest first, and take as much as possible of each item in turn;
only the last item taken can be fractional. O(n lg n) for the sort, then Θ(n).
Ties in value per weight keep the input order (stable sort). Densities are
compared exactly with rational numbers, so no floating-point surprises.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Item:
    name: str
    weight: int      # tonnes available
    value: int       # RM thousand for the whole lot


def by_density(items: Sequence[Item]) -> List[int]:
    """Indices sorted by value per weight, largest first; ties keep input order."""
    return sorted(range(len(items)), key=lambda i: Fraction(items[i].value, items[i].weight), reverse=True)


def fractional_knapsack(items: Sequence[Item], capacity, on_step: Optional[Callable] = None
                        ) -> Tuple[Fraction, List[Fraction]]:
    """Return (best total value, amount taken of each item). Exact rational arithmetic.
    on_step(event, i, amount, room_left) is an optional hook: event 'all', 'part' or 'skip'."""
    room = Fraction(capacity)
    take = [Fraction(0)] * len(items)
    total = Fraction(0)
    for i in by_density(items):
        it = items[i]
        if room <= 0:
            if on_step:
                on_step("skip", i, Fraction(0), room)
            continue
        amount = min(Fraction(it.weight), room)           # as much as fits
        take[i] = amount
        total += Fraction(it.value) * amount / it.weight  # proportional value
        room -= amount
        if on_step:
            on_step("all" if amount == it.weight else "part", i, amount, room)
    return total, take


def load(path: Path) -> List[Item]:
    with open(path, newline="") as fh:
        return [Item(r["commodity"], int(r["tonnes_available"]), int(r["value_rm_thousand"]))
                for r in csv.DictReader(fh)]


CAPACITY = 50  # tonnes, the barge's deck limit


def main() -> None:
    items = load(Path(__file__).resolve().parents[1] / "data" / "barge_cargo.csv")
    total, take = fractional_knapsack(items, CAPACITY)
    parts = [f"{items[i].name} {float(take[i]):.2f} t" + (" (part)" if take[i] < items[i].weight else "")
             for i in by_density(items) if take[i] > 0]
    print("Load plan:", ", ".join(parts))
    print(f"Cargo value: RM {float(total):.2f}k  Tonnes loaded: {float(sum(take)):.2f} of {CAPACITY}")


if __name__ == "__main__":
    main()
