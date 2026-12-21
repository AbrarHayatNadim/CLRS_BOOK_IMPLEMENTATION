"""Bellman-Ford (CLRS 4th ed., Section 22.1) applied to a real problem: spotting a
currency-arbitrage loop in a table of foreign-exchange quotes.

A loop of trades c1 -> c2 -> ... -> c1 makes money when the product of its rates is above 1.
Taking w(u, v) = -ln(rate(u, v)) turns "product > 1" into "sum of weights < 0", so an
arbitrage loop is exactly a negative-weight cycle, which BELLMAN-FORD detects.

BELLMAN-FORD(G, w, s): INITIALIZE-SINGLE-SOURCE(G, s); repeat |V| - 1 times: RELAX every
edge; then, if some edge (u, v) still has v.d > u.d + w(u, v), return FALSE (a negative
cycle is reachable from s), else TRUE. Running time Theta(V E).

Shared conventions with the Java version, so both print identical results:
- vertices are numbered by first appearance in the file; edges are relaxed in file order;
- weights are integers: w = floor(-ln(rate) * 1e6 + 0.5) (millionths of a log unit), so all
  path sums are exact; the loop's profit is computed from the quoted rates in exact decimal.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Callable, List, Optional, Tuple

INF = math.inf
SCALE = 1_000_000
Edge = Tuple[int, int, int]                       # (u, v, w)


def initialize_single_source(n: int, s: int):
    """CLRS: INITIALIZE-SINGLE-SOURCE(G, s). Returns (d, pi)."""
    d: List[float] = [INF] * n
    pi: List[Optional[int]] = [None] * n
    d[s] = 0
    return d, pi


def relax(u: int, v: int, w: int, d, pi) -> bool:
    """CLRS: RELAX(u, v, w). Returns True if v.d improved."""
    if d[u] + w < d[v]:
        d[v] = d[u] + w
        pi[v] = u
        return True
    return False


def bellman_ford(n: int, edges: List[Edge], s: int, on_step: Optional[Callable] = None):
    """CLRS BELLMAN-FORD. Returns (ok, d, pi): ok is False iff a negative cycle is reachable from s.
    on_step(event, info, d, pi) is an optional hook: events 'init', 'relax' (info = (pass, k, improved)),
    'pass' (info = pass number, after the pass), 'check' (info = index of the first violating edge or None)."""
    d, pi = initialize_single_source(n, s)
    if on_step:
        on_step("init", None, d, pi)
    for p in range(1, n):                         # CLRS: for i = 1 to |G.V| - 1
        for k, (u, v, w) in enumerate(edges):     # CLRS: for each edge (u, v) in G.E (file order)
            improved = relax(u, v, w, d, pi)
            if on_step:
                on_step("relax", (p, k, improved), d, pi)
        if on_step:
            on_step("pass", p, d, pi)
    for k, (u, v, w) in enumerate(edges):         # CLRS: for each edge (u, v): if v.d > u.d + w
        if d[u] + w < d[v]:
            if on_step:
                on_step("check", k, d, pi)
            return False, d, pi
    if on_step:
        on_step("check", None, d, pi)
    return True, d, pi


def find_negative_cycle(n: int, edges: List[Edge], d, pi) -> Optional[List[int]]:
    """Standard extension: after BELLMAN-FORD returned FALSE, do one more relaxation pass on
    copies of d and pi; the last vertex x relaxed in it leads, after n steps back along pi, onto
    a negative cycle. Returns the cycle in forward order, rotated to start at its smallest
    vertex number, or None if no edge relaxes."""
    d, pi = list(d), list(pi)
    x = None
    for u, v, w in edges:
        if relax(u, v, w, d, pi):
            x = v
    if x is None:
        return None
    for _ in range(n):                            # step back n times: now surely on the cycle
        x = pi[x]
    cyc, y = [x], pi[x]
    while y != x:
        cyc.append(y)
        y = pi[y]
    cyc.reverse()                                 # pi points backwards; make it forward
    m = cyc.index(min(cyc))
    return cyc[m:] + cyc[:m]


# ------------------------------------------------------------------ real problem
def weight(rate: str) -> int:
    """w = -ln(rate) in millionths, rounded half up (same formula as Java)."""
    return math.floor(-math.log(float(rate)) * SCALE + 0.5)


def fmt(micro: float) -> str:
    """Integer millionths -> '-1.4960' style text with 4 decimals, by integer rounding (half up)."""
    if micro == INF:
        return "inf"
    q = (abs(int(micro)) + 50) // 100
    return ("-" if micro < 0 and q else "") + f"{q // 10000}.{q % 10000:04d}"


@dataclass
class Market:
    names: List[str] = field(default_factory=list)
    edges: List[Edge] = field(default_factory=list)
    rates: List[str] = field(default_factory=list)    # quoted rate text of each edge, file order

    def vertex(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)


def load(path: Path) -> Market:
    m = Market()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            u, v = m.vertex(r["from"]), m.vertex(r["to"])
            m.edges.append((u, v, weight(r["rate"])))
            m.rates.append(r["rate"])
    return m


def cycle_weight(edges: List[Edge], cyc: List[int]) -> int:
    """Total weight around the loop, using the lightest edge for each hop."""
    return sum(min(w for u, v, w in edges if (u, v) == (a, b)) for a, b in zip(cyc, cyc[1:] + cyc[:1]))


def loop_product(m: Market, cyc: List[int]) -> Decimal:
    """Exact product of the quoted rates around the loop (best quote for each hop)."""
    p = Decimal(1)
    for a, b in zip(cyc, cyc[1:] + cyc[:1]):
        p *= max(Decimal(r) for (u, v, _), r in zip(m.edges, m.rates) if (u, v) == (a, b))
    return p


def main() -> None:
    m = load(Path(__file__).resolve().parents[1] / "data" / "fx_quotes.csv")
    s = m.names.index("MYR")
    print(f"Quotes: {len(m.edges)} between {len(m.names)} currencies (illustrative rates)")
    ok, d, pi = bellman_ford(len(m.names), m.edges, s)
    if ok:
        print("Bellman-Ford from MYR: no negative cycle, no arbitrage")
        for v, name in enumerate(m.names):
            print(f"  d({name}) = {fmt(d[v])}")
        return
    cyc = find_negative_cycle(len(m.names), m.edges, d, pi)
    p = loop_product(m, cyc)
    gain = ((p - 1) * 100).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    print("Bellman-Ford from MYR: negative cycle found")
    print("Arbitrage loop: " + " -> ".join(m.names[v] for v in cyc + cyc[:1]))
    print(f"Cycle weight: {fmt(cycle_weight(m.edges, cyc))} (sum of -ln(rate))")
    print(f"Product of rates: {p.quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)} (gain {gain}% per loop)")


if __name__ == "__main__":
    main()
