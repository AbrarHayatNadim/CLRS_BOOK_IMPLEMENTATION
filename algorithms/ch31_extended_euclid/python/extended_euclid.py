"""Extended Euclid (CLRS 4th ed., Section 31.2) applied to a real problem:
computing the private exponent d of a (toy) RSA key, d = e^-1 mod phi(n).

EXTENDED-EUCLID(a, b) returns (d, x, y) with d = gcd(a, b) = a*x + b*y:
    if b == 0: return (a, 1, 0)
    (d', x', y') = EXTENDED-EUCLID(b, a mod b)
    return (d', y', x' - floor(a/b) * y')
If gcd(e, phi) = 1 then e*x + phi*y = 1, so e*x = 1 (mod phi) and d = x mod phi.
The key in data/ is textbook-sized and insecure; it only illustrates the arithmetic.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Optional, Tuple


def extended_euclid(a: int, b: int, on_step: Optional[Callable] = None, depth: int = 0) -> Tuple[int, int, int]:
    """CLRS EXTENDED-EUCLID(a, b) for a, b >= 0. Optional hook:
    on_step("down", a, b, depth) when a call starts, on_step("up", a, b, depth, (d, x, y)) when it returns."""
    if on_step:
        on_step("down", a, b, depth)
    if b == 0:                                           # CLRS: if b == 0 return (a, 1, 0)
        res = (a, 1, 0)
    else:
        d1, x1, y1 = extended_euclid(b, a % b, on_step, depth + 1)
        res = (d1, y1, x1 - (a // b) * y1)               # CLRS: (d', y', x' - floor(a/b) y')
    if on_step:
        on_step("up", a, b, depth, res)
    return res


def mod_inverse(a: int, n: int, on_step: Optional[Callable] = None) -> int:
    """The x in [0, n) with a*x = 1 (mod n). Raises ValueError if gcd(a, n) != 1."""
    if n <= 0:
        raise ValueError("modulus must be positive")
    d, x, _ = extended_euclid(a % n, n, on_step)
    if d != 1:
        raise ValueError(f"{a} has no inverse modulo {n} (gcd = {d})")
    return x % n


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def main() -> None:
    key = load(Path(__file__).resolve().parents[1] / "data" / "toy_rsa_key.json")
    p, q, e = key["p"], key["q"], key["e"]
    n, phi = p * q, (p - 1) * (q - 1)
    g, x, y = extended_euclid(e, phi)
    d = mod_inverse(e, phi)
    print(f"n = {n}  phi(n) = {phi}  e = {e}")
    print(f"EXTENDED-EUCLID({e}, {phi}) = (d={g}, x={x}, y={y}):  {e}*({x}) + {phi}*({y}) = {e * x + phi * y}")
    print(f"Private exponent d = {x} mod {phi} = {d}  (check: {e}*{d} mod {phi} = {e * d % phi})")


if __name__ == "__main__":
    main()
