"""Hash functions (CLRS 4th ed., Section 11.3) applied to a real problem:
spreading account numbers across 8 database shards, even when the account numbers follow a pattern.

Three ways to compute a slot from an integer key k:
  division method        h(k) = k mod m                                  (11.3.1)
  multiply-shift method  h_a(k) = (k * a mod 2^w) >> (w - l),  m = 2^l   (11.3.1; a = A * 2^w)
  universal hashing      h_ab(k) = ((a k + b) mod p) mod m, a, b random  (11.3.4, family H_pm)
All arithmetic is written out explicitly (no built-in hash()), so Python and Java give identical slots.
The random (a, b) come from an explicit MINSTD generator, also identical in both languages.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

P31 = 2_147_483_647               # prime p = 2^31 - 1, larger than every key
W = 32                            # word size for multiply-shift
A_KNUTH = 2_654_435_769           # floor(2^32 * (sqrt(5) - 1) / 2), Knuth's suggested multiplier
SEED = 2026


def division(k: int, m: int) -> int:
    """CLRS division method: h(k) = k mod m."""
    return k % m


def multiply_shift(k: int, ell: int, a: int = A_KNUTH, w: int = W) -> int:
    """CLRS multiply-shift: take the low w bits of k*a, keep the top ell of them. Table size m = 2^ell."""
    if k < 0:
        raise ValueError("keys must be non-negative")
    return ((k * a) & ((1 << w) - 1)) >> (w - ell)


def minstd_next(x: int) -> int:
    """Park-Miller 'minimal standard' generator: x' = 48271 x mod (2^31 - 1)."""
    return (x * 48271) % P31


@dataclass(frozen=True)
class UniversalHash:
    """One member h_ab of the universal family H_pm = {h_ab : 1 <= a < p, 0 <= b < p}."""
    a: int
    b: int
    m: int
    p: int = P31

    def __call__(self, k: int) -> int:
        if not 0 <= k < self.p:
            raise ValueError("keys must lie in 0..p-1")
        return ((self.a * k + self.b) % self.p) % self.m

    @staticmethod
    def from_seed(seed: int, m: int, p: int = P31) -> "UniversalHash":
        """Draw a in 1..p-1 and b in 0..p-1 from the MINSTD stream started at seed."""
        x = minstd_next(seed)
        a = 1 + x % (p - 1)
        x = minstd_next(x)
        return UniversalHash(a, x % p, m, p)


def shard_loads(keys: List[int], h: Callable[[int], int], m: int,
                on_step: Optional[Callable] = None) -> List[int]:
    """Assign every key to bucket h(k) and count the keys per bucket. on_step(i, k, j) is an optional hook."""
    loads = [0] * m
    for i, k in enumerate(keys):
        j = h(k)
        loads[j] += 1
        if on_step:
            on_step(i, k, j)
    return loads


def colliding_pairs(loads: List[int]) -> int:
    """Number of unordered key pairs that share a bucket: sum of C(load, 2)."""
    return sum(c * (c - 1) // 2 for c in loads)


class ShardedStore:
    """A tiny key-value store: bucket h(k) holds a list of (key, value) pairs (chaining)."""

    def __init__(self, h: Callable[[int], int], m: int):
        self.h, self.m = h, m
        self.buckets: List[List[Tuple[int, object]]] = [[] for _ in range(m)]

    def put(self, k: int, v: object) -> None:
        b = self.buckets[self.h(k)]
        for i, (kk, _) in enumerate(b):
            if kk == k:
                b[i] = (k, v)
                return
        b.append((k, v))

    def get(self, k: int) -> Optional[object]:
        for kk, v in self.buckets[self.h(k)]:
            if kk == k:
                return v
        return None

    def delete(self, k: int) -> bool:
        b = self.buckets[self.h(k)]
        for i, (kk, _) in enumerate(b):
            if kk == k:
                del b[i]
                return True
        return False


def load(path: Path) -> List[int]:
    with open(path, newline="") as f:
        return [int(r["account_id"]) for r in csv.DictReader(f)]


def methods(m: int = 8) -> List[Tuple[str, Callable[[int], int]]]:
    ell = m.bit_length() - 1
    assert 1 << ell == m, "multiply-shift needs m = 2^l"
    u = UniversalHash.from_seed(SEED, m)
    return [("Division k mod 8", lambda k: division(k, m)),
            ("Multiply-shift", lambda k: multiply_shift(k, ell)),
            (f"Universal a={u.a} b={u.b}", u)]


def main() -> None:
    keys = load(Path(__file__).resolve().parents[1] / "data" / "accounts.csv")
    m = 8
    for name, h in methods(m):
        loads = shard_loads(keys, h, m)
        print(f"{name}: loads {' '.join(map(str, loads))}  max {max(loads)}  colliding pairs {colliding_pairs(loads)}")
    n = len(keys)
    print(f"Keys: {n}  Shards: {m}  Ideal colliding pairs C(n,2)/m = {n * (n - 1) // 2 / m:.2f}")


if __name__ == "__main__":
    main()
