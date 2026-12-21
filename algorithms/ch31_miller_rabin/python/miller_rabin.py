"""Miller-Rabin primality test (CLRS 4th ed., Section 31.8) applied to a real problem:
screening random candidates while generating primes for cryptographic keys.

PSEUDOPRIME(n): the Fermat test with base 2, a^(n-1) = 1 (mod n). Fooled by base-2 pseudoprimes
and by Carmichael numbers (561, 1105, 8911, ...), which satisfy a^(n-1) = 1 for every a coprime to n.
WITNESS(a, n): write n - 1 = 2^t * u with u odd; x0 = a^u mod n; square t times. a is a witness
to compositeness if some x_i = 1 while x_{i-1} is neither 1 nor n - 1 (a non-trivial square root
of 1) or if x_t != 1 (Fermat fails).
MILLER-RABIN(n, s): try s bases a = RANDOM(1, n - 1); error probability at most 2^-s (CLRS, Section 31.8).

Randomness: SplitMix64 (identical in the Java version) seeded from data/key_candidates.json, so both
languages pick the same bases. Real key generation must use a cryptographically secure generator.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

MASK64 = (1 << 64) - 1


class SplitMix64:
    """state += 0x9E3779B97F4A7C15; z = (z ^ z>>30) * 0xBF58476D1CE4E5B9; z = (z ^ z>>27) * 0x94D049BB133111EB;
    return z ^ z>>31.  below(bound) = next mod bound (unsigned)."""

    def __init__(self, seed: int):
        self.state = seed & MASK64

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        return z ^ (z >> 31)

    def randint(self, lo: int, hi: int) -> int:
        """CLRS RANDOM(lo, hi), inclusive."""
        return lo + self.next_u64() % (hi - lo + 1)


def modular_exponentiation(a: int, b: int, n: int) -> int:
    """CLRS MODULAR-EXPONENTIATION (Section 31.6), left to right over the bits of b."""
    d = 1
    a %= n
    for i in range(b.bit_length() - 1, -1, -1):
        d = d * d % n
        if (b >> i) & 1:
            d = d * a % n
    return d % n


def pseudoprime(n: int) -> bool:
    """CLRS PSEUDOPRIME(n): True ("prime") if 2^(n-1) = 1 (mod n). Can be fooled."""
    return modular_exponentiation(2, n - 1, n) == 1


@dataclass
class WitnessRun:
    a: int
    t: int
    u: int
    xs: List[int]                 # x_0, x_1, ... as far as WITNESS computed them
    is_witness: bool
    reason: str                   # "sqrt" (non-trivial square root of 1), "fermat" (x_t != 1) or "" (not a witness)


def witness(a: int, n: int, run: Optional[List[WitnessRun]] = None) -> bool:
    """CLRS WITNESS(a, n) for odd n > 2. If run is a list, the details are appended to it."""
    t, u = 0, n - 1
    while u % 2 == 0:                                  # n - 1 = 2^t u, u odd
        t, u = t + 1, u // 2
    x = modular_exponentiation(a, u, n)                # x_0 = a^u mod n
    xs = [x]
    result, reason = None, ""
    for _ in range(t):                                 # CLRS: for i = 1 to t
        x_new = x * x % n
        xs.append(x_new)
        if x_new == 1 and x != 1 and x != n - 1:       # non-trivial square root of 1
            result, reason = True, "sqrt"
            break
        x = x_new
    if result is None:
        result = xs[-1] != 1                           # CLRS: if x_t != 1 return TRUE
        reason = "fermat" if result else ""
    if run is not None:
        run.append(WitnessRun(a, t, u, xs, result, reason))
    return result


@dataclass
class Verdict:
    n: int
    probably_prime: bool
    rounds_used: int
    witness: Optional[int]
    runs: List[WitnessRun] = field(default_factory=list)


def miller_rabin(n: int, s: int, rng: SplitMix64, on_step: Optional[Callable] = None) -> Verdict:
    """CLRS MILLER-RABIN(n, s) for odd n > 2. on_step(n, j, run) after each round j (1-based)."""
    runs: List[WitnessRun] = []
    for j in range(1, s + 1):                          # CLRS: for j = 1 to s
        a = rng.randint(1, n - 1)                      # a = RANDOM(1, n - 1)
        w = witness(a, n, runs)
        if on_step:
            on_step(n, j, runs[-1])
        if w:
            return Verdict(n, False, j, a, runs)       # COMPOSITE (definitely)
    return Verdict(n, True, s, None, runs)             # PRIME (almost surely)


def is_probable_prime(n: int, s: int, rng: SplitMix64) -> bool:
    """Handles every n: small and even values directly, odd n > 2 with MILLER-RABIN."""
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    return miller_rabin(n, s, rng).probably_prime


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def describe(v: Verdict) -> str:
    if v.probably_prime:
        return f"prime (passed {v.rounds_used} rounds)"
    run = v.runs[-1]
    how = "non-trivial square root of 1" if run.reason == "sqrt" else "Fermat test fails"
    return f"composite (witness a = {v.witness} in round {v.rounds_used}: {how})"


def main() -> None:
    cfg = load(Path(__file__).resolve().parents[1] / "data" / "key_candidates.json")
    rng = SplitMix64(cfg["seed"])
    fooled, primes = 0, []
    for n in cfg["candidates"]:
        f = pseudoprime(n)
        v = miller_rabin(n, cfg["rounds"], rng)
        if f and not v.probably_prime:
            fooled += 1
        if v.probably_prime:
            primes.append(n)
        print(f"{n}: Fermat base 2 says {'prime' if f else 'composite'}; Miller-Rabin: {describe(v)}")
    print(f"Primes kept for keys: {', '.join(map(str, primes))}")
    print(f"Composites that fooled the Fermat test but not Miller-Rabin: {fooled}")


if __name__ == "__main__":
    main()
