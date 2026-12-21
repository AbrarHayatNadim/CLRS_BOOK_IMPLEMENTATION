"""String matching with a finite automaton (CLRS 4th ed., Section 32.3) applied to a
real problem: a login monitor scans one account's event stream (F = failed login,
S = success, L = logout) for the brute-force signature FFFS: three failures in a row
and then a success, a sign that a guessed password worked.

COMPUTE-TRANSITION-FUNCTION(P, Sigma) builds delta(q, a) = the length of the longest
prefix of P that is a suffix of P[:q] + a. FINITE-AUTOMATON-MATCHER(T, delta, n, m)
then reads each event once: state q = how much of the signature is in progress.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple


@dataclass
class Stats:
    suffix_checks: int = 0     # "is P_k a suffix of P_q a?" tests while building delta
    transitions: int = 0       # automaton moves while scanning the text


def compute_transition_function(P: str, sigma: str, stats: Optional[Stats] = None,
                                on_step: Optional[Callable] = None) -> List[Dict[str, int]]:
    """delta[q][a] for q = 0..m. on_step("delta", q, a, k) after each entry."""
    m = len(P)
    delta: List[Dict[str, int]] = [dict() for _ in range(m + 1)]
    for q in range(m + 1):                       # CLRS: for q = 0 to m
        for a in sigma:                          # CLRS: for each character a in Sigma
            k = min(m + 1, q + 2)                # CLRS: k = min(m + 1, q + 2)
            w = P[:q] + a
            while True:                          # CLRS: repeat k = k - 1 until P_k is a suffix of P_q a
                k -= 1
                if stats:
                    stats.suffix_checks += 1
                if w.endswith(P[:k]):
                    break
            delta[q][a] = k
            if on_step:
                on_step("delta", q, a, k)
    return delta


def finite_automaton_matcher(T: str, delta: List[Dict[str, int]], m: int, stats: Optional[Stats] = None,
                             on_step: Optional[Callable] = None) -> List[int]:
    """Every valid shift (0-based). on_step("read", i, q_before, q_after, hit) per character."""
    q = 0
    shifts: List[int] = []
    if m == 0:
        return list(range(len(T) + 1))
    for i, a in enumerate(T):                    # CLRS: for i = 1 to n
        before = q
        q = delta[q][a]                          # CLRS: q = delta(q, T[i])
        if stats:
            stats.transitions += 1
        hit = q == m
        if hit:                                  # CLRS: if q == m, pattern occurs with shift i - m
            shifts.append(i - m + 1)
        if on_step:
            on_step("read", i, before, q, hit)
    return shifts


def match(T: str, P: str, sigma: str) -> List[int]:
    if not P:
        return list(range(len(T) + 1))
    return finite_automaton_matcher(T, compute_transition_function(P, sigma), len(P))


def load(folder: Path) -> Tuple[str, str, List[Tuple[str, str]]]:
    cfg = {}
    for line in (folder / "signature.txt").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            k, v = line.split("=", 1)
            cfg[k.strip()] = v.strip()
    with open(folder / "auth_log.csv", newline="") as f:
        events = [(r["time"], r["event"]) for r in csv.DictReader(f)]
    return cfg["alphabet"], cfg["pattern"], events


def main() -> None:
    sigma, P, events = load(Path(__file__).resolve().parents[1] / "data")
    T = "".join(e for _, e in events)
    st = Stats()
    delta = compute_transition_function(P, sigma, st)
    print(f"Signature {P} over {{{','.join(sigma)}}}; events {T} (n={len(T)})")
    for q in range(len(P) + 1):
        print(f"delta({q}) " + " ".join(f"{a}->{delta[q][a]}" for a in sigma))
    shifts = finite_automaton_matcher(T, delta, len(P), st)
    print(f"Matches at shifts {shifts}  Alerts at " + ", ".join(events[s + len(P) - 1][0] for s in shifts))
    print(f"Suffix checks: {st.suffix_checks}  Transitions: {st.transitions}")


if __name__ == "__main__":
    main()
