"""Rabin-Karp matching (CLRS 4th ed., Section 32.2) applied to a real problem:
an anti-mule-account filter scans the digit stream of a transfer reference for
the fragment of a blacklisted account number.

RABIN-KARP-MATCHER(T, P, n, m, d, q): treat each length-m window as an m-digit
number in radix d, keep it modulo q with a rolling update
    t_{s+1} = (d (t_s - T[s+1] h) + T[s+m+1]) mod q,   h = d^(m-1) mod q,
and only compare characters when t_s == p. Equal hashes with different text
are "spurious hits". We use the CLRS example parameters d = 10, q = 13.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional


def digit_value(ch: str) -> int:
    """Value of a character in radix d: digits map to 0-9, anything else to its code point."""
    return ord(ch) - 48 if "0" <= ch <= "9" else ord(ch)


@dataclass
class Stats:
    hash_hits: int = 0                     # windows with t_s == p (valid or spurious)
    comparisons: int = 0                   # character comparisons made while verifying hits
    spurious: List[int] = field(default_factory=list)


def rabin_karp_matcher(T: str, P: str, d: int = 10, q: int = 13, stats: Optional[Stats] = None,
                       on_step: Optional[Callable] = None) -> List[int]:
    """Return every valid shift (0-based, overlaps included).
    on_step("pre", p, t0, h) after preprocessing; on_step("shift", s, t_s, hit, ok) per shift."""
    n, m = len(T), len(P)
    if m == 0:
        return list(range(n + 1))
    if m > n:
        return []
    st = stats if stats is not None else Stats()
    h = pow(d, m - 1, q)                   # CLRS: h = d^(m-1) mod q
    p = t = 0
    for i in range(m):                     # CLRS: preprocessing, Horner's rule
        p = (d * p + digit_value(P[i])) % q
        t = (d * t + digit_value(T[i])) % q
    if on_step:
        on_step("pre", p, t, h)
    shifts: List[int] = []
    for s in range(n - m + 1):             # CLRS: for s = 0 to n - m
        ok = False
        if p == t:                         # hash hit: verify P[1:m] == T[s+1:s+m]
            st.hash_hits += 1
            k = 0
            while k < m:
                st.comparisons += 1
                if T[s + k] != P[k]:
                    break
                k += 1
            ok = k == m
            if ok:
                shifts.append(s)
            else:
                st.spurious.append(s)
        if on_step:
            on_step("shift", s, t, p == t, ok)
        if s < n - m:                      # CLRS: t_{s+1} = (d(t_s - T[s+1]h) + T[s+m+1]) mod q
            t = (d * (t - digit_value(T[s]) * h) + digit_value(T[s + m])) % q
    return shifts


def load(path: Path) -> Dict[str, str]:
    cfg = {}
    for line in path.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            k, v = line.split("=", 1)
            cfg[k.strip()] = v.strip()
    return cfg


def main() -> None:
    cfg = load(Path(__file__).resolve().parents[1] / "data" / "reference_scan.txt")
    T, P, d, q = cfg["text"], cfg["pattern"], int(cfg["radix"]), int(cfg["modulus"])
    st = Stats()
    pre = {}
    shifts = rabin_karp_matcher(T, P, d, q, st, on_step=lambda e, *a: pre.setdefault(e, a))
    p, t0, h = pre["pre"]
    print(f"Pattern {P} in {T} (n={len(T)}, m={len(P)}, d={d}, q={q})")
    print(f"h = {h}  p mod q = {p}  t0 mod q = {t0}")
    print(f"Matches at shifts {shifts}  Spurious hits at shifts {st.spurious}")
    print(f"Hash hits: {st.hash_hits}  Character comparisons: {st.comparisons}")


if __name__ == "__main__":
    main()
