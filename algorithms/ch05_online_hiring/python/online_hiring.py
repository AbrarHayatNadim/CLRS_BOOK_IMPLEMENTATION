"""The online hiring problem / secretary problem (CLRS 4th ed., Section 5.4.4) applied to a real
problem: a landlord accepting a tenant's rent offer when offers arrive one a day and a refused
tenant moves on for good.

ONLINE-MAXIMUM(k, n): reject the first k candidates but remember the best score among them;
then accept the first later candidate who beats that score (or the last one if none does).
In a random arrival order the probability of accepting the overall best is
    Pr{success} = (k/n) * sum_{i=k+1}^{n} 1/(i-1)   (k >= 1),     Pr = 1/n for k = 0,
which is at least (k/n)(ln n - ln k); it is maximised near k = n/e, giving about 1/e ≈ 0.368.

Randomness for the simulation: the seeded 64-bit LCG (Knuth's MMIX constants) shared with Java,
    state = state * 6364136223846793005 + 1442695040888963407  (mod 2^64)
    RANDOM(lo, hi) = lo + (state >> 33) % (hi - lo + 1)
plus RANDOMLY-PERMUTE to produce random arrival orders.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

MASK = (1 << 64) - 1
SEED = 2026


class LCG:
    """state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64)."""

    def __init__(self, seed: int):
        self.state = seed & MASK

    def randint(self, lo: int, hi: int) -> int:
        """CLRS RANDOM(lo, hi): an integer in [lo, hi]."""
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & MASK
        return lo + (self.state >> 33) % (hi - lo + 1)


def randomly_permute(A: List, rng: LCG) -> None:
    """CLRS RANDOMLY-PERMUTE (0-based)."""
    n = len(A)
    for i in range(n):
        j = rng.randint(i, n - 1)
        A[i], A[j] = A[j], A[i]


def online_maximum(k: int, scores: Sequence[float], on_step: Optional[Callable] = None) -> int:
    """CLRS ONLINE-MAXIMUM(k, n): 0-based index of the accepted candidate.
    on_step("observe", i, best) for the first k; on_step("consider", i, best) afterwards;
    on_step("accept", i, best) when one is accepted."""
    n = len(scores)
    if n == 0:
        raise ValueError("no candidates")
    if not 0 <= k < n:
        raise ValueError("need 0 <= k < n")
    best = -math.inf                               # CLRS: bestscore = -infinity
    for i in range(k):                             # CLRS: for i = 1 to k  (look, never accept)
        if scores[i] > best:
            best = scores[i]
        if on_step:
            on_step("observe", i, best)
    for i in range(k, n):                          # CLRS: for i = k + 1 to n
        if on_step:
            on_step("consider", i, best)
        if scores[i] > best:
            if on_step:
                on_step("accept", i, best)
            return i
    if on_step:
        on_step("accept", n - 1, best)
    return n - 1                                   # CLRS: return n (forced to take the last)


def best_k(n: int) -> int:
    """CLRS's choice k = n/e, rounded down."""
    return int(n / math.e)


def success_probability(k: int, n: int) -> float:
    """Exact Pr{ONLINE-MAXIMUM(k, n) picks the best} for a uniformly random order."""
    if k == 0:
        return 1.0 / n
    return k / n * sum(1.0 / (i - 1) for i in range(k + 1, n + 1))


def fixed4(num: int, den: int) -> str:
    """num/den rounded half up to 4 decimals with integer arithmetic (identical in Java)."""
    x = (num * 10000 * 2 + den) // (2 * den)
    return f"{x // 10000}.{x % 10000:04d}"


def simulate(n: int, trials: int, rng: LCG) -> List[int]:
    """wins[k] = how many of `trials` random orders of ranks 0..n-1 ONLINE-MAXIMUM(k) wins, for every k."""
    wins = [0] * n
    ranks = list(range(n))
    for _ in range(trials):
        a = list(ranks)
        randomly_permute(a, rng)
        for k in range(n):
            if a[online_maximum(k, a)] == n - 1:
                wins[k] += 1
    return wins


def load(path: Path) -> List[Tuple[str, int]]:
    with open(path, newline="") as f:
        return [(r["tenant"], int(r["rent"])) for r in csv.DictReader(f)]


def main() -> None:
    offers = load(Path(__file__).resolve().parents[1] / "data" / "offers.csv")
    rents = [r for _, r in offers]
    n = len(rents)
    k = best_k(n)
    i = online_maximum(k, rents)
    print(f"n = {n} offers, observe k = {k} (n/e = {n / math.e:.2f}), benchmark RM {max(rents[:k])}")
    print(f"Accepted day {i + 1}: {offers[i][0]} at RM {rents[i]}; best offer was RM {max(rents)}: "
          f"{'best chosen' if rents[i] == max(rents) else 'missed the best'}")
    rng = LCG(SEED)
    trials = 10000
    wins = simulate(n, trials, rng)
    print(f"Success rate over {trials} random orders (simulated / exact):")
    for kk in range(n):
        mark = "  <- k = n/e" if kk == k else ""
        print(f"  k = {kk}: {fixed4(wins[kk], trials)} / {success_probability(kk, n):.4f}{mark}")
    wins100 = simulate(100, 5000, rng)
    k100 = best_k(100)
    print(f"n = 100, k = {k100}: {fixed4(wins100[k100], 5000)} simulated / {success_probability(k100, 100):.4f} exact "
          f"(1/e = {1 / math.e:.4f})")


if __name__ == "__main__":
    main()
