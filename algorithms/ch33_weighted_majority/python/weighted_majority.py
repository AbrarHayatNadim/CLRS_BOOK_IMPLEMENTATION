"""WEIGHTED-MAJORITY, the multiplicative-weights method (CLRS 4th ed., Section 33.2), applied to a real problem:
combining four analysts' daily up/down calls on the FBM KLCI index into one call, trusting the accurate ones more.

WEIGHTED-MAJORITY(E, T, n, gamma):
  every expert starts with weight 1;
  each day, add the weights of the experts predicting "up" and of those predicting "down", and predict the side
  with the larger total (ties: "up");
  when the outcome is revealed, multiply the weight of every expert that was wrong by (1 - gamma).

Mistake bound proved in CLRS Section 33.2 (for 0 < gamma <= 1/2): if the best expert makes m* mistakes,
the algorithm makes at most  2 (1 + gamma) m* + (2 ln n) / gamma  mistakes, whatever the sequence of outcomes.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional


@dataclass
class Result:
    predictions: str
    mistakes: int
    expert_mistakes: List[int]
    weights: List[float]


def weighted_majority(calls: List[str], outcomes: str, gamma: float,
                      on_step: Optional[Callable] = None) -> Result:
    """calls[i] = expert i's predictions ("U"/"D" per day); outcomes = the actual moves.
    on_step(event, info) reports each "round" with the weights before and after the update."""
    if not 0 < gamma <= 0.5:
        raise ValueError("gamma must be in (0, 1/2]")
    n, T = len(calls), len(outcomes)
    w = [1.0] * n                                    # CLRS: w_i = 1 for every expert
    preds, m = [], 0
    em = [0] * n
    for t in range(T):
        up = 0.0
        down = 0.0
        for i in range(n):                           # upweight and downweight
            if calls[i][t] == "U":
                up += w[i]
            else:
                down += w[i]
        o = "U" if up >= down else "D"               # weighted majority vote (ties go to "up")
        preds.append(o)
        r = outcomes[t]
        before = w[:]
        if o != r:
            m += 1
        for i in range(n):                           # penalise every wrong expert
            if calls[i][t] != r:
                w[i] = w[i] * (1.0 - gamma)
                em[i] += 1
        if on_step:
            on_step("round", {"t": t, "up": up, "down": down, "o": o, "r": r, "before": before,
                              "after": w[:], "m": m, "em": em[:]})
    return Result("".join(preds), m, em, w)


def mistake_bound(best: int, n: int, gamma: float) -> float:
    """2 (1 + gamma) m* + 2 ln n / gamma."""
    return 2.0 * (1.0 + gamma) * best + 2.0 * math.log(n) / gamma


def load(path: Path):
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    names = rows[0][2:]
    outcomes = "".join(r[1] for r in rows[1:])
    calls = ["".join(r[2 + i] for r in rows[1:]) for i in range(len(names))]
    return names, calls, outcomes


GAMMA = 0.25


def main() -> None:
    names, calls, outcomes = load(Path(__file__).resolve().parents[1] / "data" / "klci_calls.csv")
    res = weighted_majority(calls, outcomes, GAMMA)
    print("actual:      " + outcomes)
    print("predictions: " + res.predictions)
    for nm, k, w in zip(names, res.expert_mistakes, res.weights):
        print(f"{nm}: mistakes {k}, final weight {w:.6f}")
    best = min(res.expert_mistakes)
    print(f"weighted majority: {res.mistakes} mistakes; best expert {best}; "
          f"bound {mistake_bound(best, len(names), GAMMA):.2f}")


if __name__ == "__main__":
    main()
