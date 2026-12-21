"""Rent-or-buy (CLRS 4th ed., Section 27.1, told there as waiting for an elevator or taking the stairs),
applied to a real problem: keep renting a cloud GPU server by the day, or buy one, when nobody knows how
many days the project will last.

Renting costs r per day; buying costs B once, after which further days are free. A project lasts d days,
but d is revealed only when the project ends (online). The offline optimum knows d:
    OPT(d) = min(d * r, B).
A deterministic online strategy is "rent until day t - 1, buy at the start of day t":
    cost_t(d) = d * r                  if d < t
              = (t - 1) * r + B        otherwise.
Its competitive ratio is the worst case of cost_t(d) / OPT(d) over all d; the worst d is d = t
(the project ends right after buying). BREAK-EVEN buys on the first day t with t * r >= B, i.e.
t = ceil(B / r). It is always < 2-competitive, and exactly (2 - r/B)-competitive when r divides B,
which is the best possible for any deterministic strategy (checked exhaustively in the tests).
All costs are integers; ratios are exact Fractions.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Callable, List, Optional, Tuple


def opt_cost(d: int, r: int, B: int) -> int:
    """Offline optimum: knowing d, either rent every day or buy on day 1."""
    return min(d * r, B)


def threshold_cost(d: int, t: int, r: int, B: int) -> int:
    """Online strategy 'buy at the start of day t' (t >= 1) on a project of d days."""
    return d * r if d < t else (t - 1) * r + B


def break_even_day(r: int, B: int) -> int:
    """BREAK-EVEN: the first day t with t * r >= B."""
    return -(-B // r)


def run_break_even(d: int, r: int, B: int, on_step: Optional[Callable] = None) -> int:
    """Day-by-day online run of BREAK-EVEN. on_step(day, action, paid) with action 'rent', 'buy' or 'own'."""
    t, paid, owned = break_even_day(r, B), 0, False
    for day in range(1, d + 1):                          # the online algorithm only learns "one more day"
        if owned:
            action = "own"
        elif day < t:
            paid += r
            action = "rent"
        else:
            paid += B
            owned, action = True, "buy"
        if on_step:
            on_step(day, action, paid)
    return paid


def worst_ratio(t: int, r: int, B: int) -> Fraction:
    """Competitive ratio of 'buy on day t': max over d of cost/OPT, attained at d = t."""
    return Fraction(threshold_cost(t, t, r, B), opt_cost(t, r, B))


def worst_ratio_brute(t: int, r: int, B: int, horizon: int) -> Fraction:
    return max(Fraction(threshold_cost(d, t, r, B), opt_cost(d, r, B)) for d in range(1, horizon + 1))


def best_threshold(r: int, B: int, t_max: int) -> Tuple[int, Fraction]:
    return min(((t, worst_ratio(t, r, B)) for t in range(1, t_max + 1)), key=lambda p: (p[1], p[0]))


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def main(path: Optional[str] = None) -> None:
    cfg = load(path or Path(__file__).resolve().parents[1] / "data" / "gpu_projects.json")
    r, B = cfg["rent_per_day"], cfg["buy_price"]
    t = break_even_day(r, B)
    wr = worst_ratio(t, r, B)
    print(f"Rent RM {r}/day, buy RM {B}: BREAK-EVEN buys on day {t}; competitive ratio {wr} = {float(wr):.3f}")
    bt, bw = best_threshold(r, B, 4 * t)
    print(f"Best deterministic day to buy: {bt} (ratio {float(bw):.3f}); always renting has no bounded ratio")
    tot, worst = [0, 0, 0, 0], [Fraction(0)] * 3
    for p in cfg["projects"]:
        d = p["days"]
        costs = [d * r, B, run_break_even(d, r, B), opt_cost(d, r, B)]
        tot = [a + b for a, b in zip(tot, costs)]
        worst = [max(w, Fraction(c, costs[3])) for w, c in zip(worst, costs)]
        print(f"{p['name']} ({d} days): always rent {costs[0]}, buy now {costs[1]}, break-even {costs[2]}, "
              f"offline OPT {costs[3]}, ratio {costs[2] / costs[3]:.3f}")
    print(f"Total: always rent {tot[0]}, buy now {tot[1]}, break-even {tot[2]}, offline OPT {tot[3]}")
    print(f"Worst ratio on these projects: always rent {float(worst[0]):.3f}, buy now {float(worst[1]):.3f}, "
          f"break-even {float(worst[2]):.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
