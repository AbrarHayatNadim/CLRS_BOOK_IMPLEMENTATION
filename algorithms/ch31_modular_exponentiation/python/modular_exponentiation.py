"""Modular exponentiation by repeated squaring (CLRS 4th ed., Section 31.6) applied to a
real problem: decrypting an RSA ciphertext, m = c^d mod n, the core operation of HTTPS
key exchange and digital signatures.

Left-to-right binary method over the bits b_k ... b_0 of the exponent b:
    c = 0; d = 1
    for i = k downto 0:
        c = 2c;  d = d*d mod n            (square)
        if b_i == 1: c = c + 1; d = d*a mod n   (multiply)
Invariant: d = a^c mod n, where c is the binary prefix of b read so far.
The 4th edition states MODULAR-EXPONENTIATION recursively (b even: square the result for b/2;
b odd: multiply the result for b - 1 by a); unrolled, it performs the same squarings and
multiplications as this loop. The key in data/ is textbook-sized and insecure.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional


@dataclass
class Stats:
    squarings: int = 0
    multiplications: int = 0


def modular_exponentiation(a: int, b: int, n: int, stats: Optional[Stats] = None,
                           on_step: Optional[Callable] = None) -> int:
    """a^b mod n for b >= 0, n >= 1. on_step(i, bit, c, d) is called after each bit (i counts down)."""
    if n < 1 or b < 0:
        raise ValueError("need n >= 1 and b >= 0")
    a %= n
    c, d = 0, 1
    for i in range(b.bit_length() - 1, -1, -1):   # CLRS: for i = k downto 0
        bit = (b >> i) & 1
        c = 2 * c
        d = d * d % n                              # square
        if stats:
            stats.squarings += 1
        if bit == 1:
            c = c + 1
            d = d * a % n                          # multiply
            if stats:
                stats.multiplications += 1
        if on_step:
            on_step(i, bit, c, d)
    assert c == b
    return d % n


def modular_exponentiation_recursive(a: int, b: int, n: int) -> int:
    """The 4th edition's recursive formulation, used as a cross-check."""
    if b == 0:
        return 1 % n
    if b % 2 == 0:
        d = modular_exponentiation_recursive(a, b // 2, n)
        return d * d % n
    d = modular_exponentiation_recursive(a, b - 1, n)
    return a * d % n


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def main() -> None:
    job = load(Path(__file__).resolve().parents[1] / "data" / "decrypt_job.json")
    n, e, d, c = job["n"], job["e"], job["d"], job["ciphertext"]
    st = Stats()
    m = modular_exponentiation(c, d, n, st)
    print(f"Decrypt: {c}^{d} mod {n} = {m}")
    print(f"Exponent bits: {d:b} ({d.bit_length()} bits)  squarings: {st.squarings}  multiplications: {st.multiplications}"
          f"  (naive: {d - 1} multiplications)")
    print(f"Re-encrypt check: {m}^{e} mod {n} = {modular_exponentiation(m, e, n)}")


if __name__ == "__main__":
    main()
