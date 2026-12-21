"""The hiring problem (CLRS 4th ed., Sections 5.1-5.3) applied to a real problem:
how often a fintech replaces its contract developer when an agency sends candidates one by one.

HIRE-ASSISTANT(n): best = 0 (a dummy, least-qualified candidate); for i = 1..n interview
candidate i, and if i is better than best, hire i (firing best). Cost = n*c_i + m*c_h where m is
the number of hires. Worst case (candidates in increasing quality): m = n.

RANDOMIZED-HIRE-ASSISTANT(n): first RANDOMLY-PERMUTE the candidate list, then run HIRE-ASSISTANT.
Candidate i is hired with probability 1/i (it must be the best of the first i), so the expected
number of hires is H_n = 1 + 1/2 + ... + 1/n = ln n + O(1), for every input order.

Randomness comes from a seeded 64-bit LCG (Knuth's MMIX constants) shared with the Java version:
    state = state * 6364136223846793005 + 1442695040888963407  (mod 2^64)
    RANDOM(lo, hi) = lo + (state >> 33) % (hi - lo + 1)
so both languages make identical choices and print identical statistics.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

MASK = (1 << 64) - 1
SEED = 2021
INTERVIEW_COST = 200      # RM per interview (c_i)
HIRE_COST = 3000          # RM per hire: agency fee + onboarding (c_h)


class LCG:
    """state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64)."""

    def __init__(self, seed: int):
        self.state = seed & MASK

    def randint(self, lo: int, hi: int) -> int:
        """CLRS RANDOM(lo, hi): an integer in [lo, hi]."""
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & MASK
        return lo + (self.state >> 33) % (hi - lo + 1)


def randomly_permute(A: List, rng: LCG) -> None:
    """CLRS RANDOMLY-PERMUTE: for i = 1..n swap A[i] with A[RANDOM(i, n)] (0-based here)."""
    n = len(A)
    for i in range(n):
        j = rng.randint(i, n - 1)
        A[i], A[j] = A[j], A[i]


@dataclass
class Result:
    hired: List[int]          # positions (0-based) of the candidates hired, in order
    interviews: int

    @property
    def hires(self) -> int:
        return len(self.hired)

    def cost(self, ci: int = INTERVIEW_COST, ch: int = HIRE_COST) -> int:
        return self.interviews * ci + self.hires * ch


def hire_assistant(scores: Sequence[int], on_step: Optional[Callable] = None) -> Result:
    """CLRS HIRE-ASSISTANT. on_step("interview", i, best) and on_step("hire", i, previous_best)."""
    best = None                                    # CLRS: candidate 0 is a least-qualified dummy
    hired = []
    for i, sc in enumerate(scores):                # CLRS: for i = 1 to n
        if on_step:
            on_step("interview", i, best)          # interview candidate i
        if best is None or sc > scores[best]:      # strictly better than the current assistant
            if on_step:
                on_step("hire", i, best)
            best = i                               # fire the old one, hire candidate i
            hired.append(i)
    return Result(hired, len(scores))


def randomized_hire_assistant(scores: Sequence[int], rng: LCG,
                              on_step: Optional[Callable] = None) -> Tuple[List[int], Result]:
    """CLRS RANDOMIZED-HIRE-ASSISTANT: permute, then hire. Returns (order of original indices, result)."""
    order = list(range(len(scores)))
    randomly_permute(order, rng)
    return order, hire_assistant([scores[k] for k in order], on_step)


def harmonic(n: int) -> float:
    return sum(1.0 / k for k in range(1, n + 1))


def fixed4(num: int, den: int) -> str:
    """num/den rounded half-up to 4 decimals, with integer arithmetic (identical in Java)."""
    x = (num * 10000 * 2 + den) // (2 * den)
    return f"{x // 10000}.{x % 10000:04d}"


def simulate(n: int, trials: int, rng: LCG) -> Tuple[int, List[int]]:
    """Total hires over `trials` random orders of n distinct ranks, and the histogram of hires per run."""
    total, hist = 0, [0] * (n + 1)
    for _ in range(trials):
        _, r = randomized_hire_assistant(list(range(n)), rng)
        total += r.hires
        hist[r.hires] += 1
    return total, hist


def load(path: Path) -> List[Tuple[str, int]]:
    with open(path, newline="") as f:
        return [(r["candidate"], int(r["score"])) for r in csv.DictReader(f)]


def main() -> None:
    cands = load(Path(__file__).resolve().parents[1] / "data" / "candidates.csv")
    names = [c for c, _ in cands]
    scores = [s for _, s in cands]
    n = len(scores)
    r = hire_assistant(scores)
    print(f"Agency order: hired {', '.join(names[i] for i in r.hired)}")
    print(f"  hires {r.hires} of {n}, cost RM {r.cost()}")
    rng = LCG(SEED)
    order, rr = randomized_hire_assistant(scores, rng)
    print(f"Shuffled order: {', '.join(names[k] for k in order)}")
    print(f"  hired {', '.join(names[order[i]] for i in rr.hired)}; hires {rr.hires}, cost RM {rr.cost()}")
    total, hist = simulate(n, 10000, rng)
    print(f"n = {n}: average hires over 10000 shuffles {fixed4(total, 10000)} vs H_{n} = {harmonic(n):.4f}")
    print("  hires histogram: " + " ".join(f"{k}:{hist[k]}" for k in range(1, n + 1)))
    total100, _ = simulate(100, 5000, rng)
    print(f"n = 100: average hires over 5000 shuffles {fixed4(total100, 5000)} vs H_100 = {harmonic(100):.4f}")
    print(f"Expected cost for n = {n}: RM {n * INTERVIEW_COST + HIRE_COST * harmonic(n):.0f} "
          f"(worst case RM {n * (INTERVIEW_COST + HIRE_COST)})")


if __name__ == "__main__":
    main()
