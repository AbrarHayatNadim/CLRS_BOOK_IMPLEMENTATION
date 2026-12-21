"""RECURSIVE-FFT and polynomial multiplication (CLRS 4th ed., Sections 30.1-30.2) applied to a real problem:
multiplying large integers, the job of arbitrary-precision libraries (cryptography, computer algebra).

An integer with decimal digits d_0 (least significant) ... d_{m-1} is the polynomial A(x) = sum d_j x^j at x = 10.
The product of two integers is C(10) with C = A * B, whose coefficients are the convolution of the digit vectors.

CLRS route (Figure 30.1):
  1. pad both coefficient vectors to n = a power of 2 >= 2m (the degree bound of the product),
  2. evaluate: y = DFT_n(a), z = DFT_n(b) with RECURSIVE-FFT, Theta(n lg n),
  3. pointwise multiply y_k * z_k, Theta(n),
  4. interpolate: c = DFT_n^{-1}(y * z) (the same FFT with omega_n^{-1}, then divide by n), Theta(n lg n),
  5. round the coefficients to integers and propagate carries.
CLRS uses omega_n = e^{2 pi i / n} for the forward DFT; this code does the same.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Callable, List, Optional


def recursive_fft(a: List[complex], invert: bool = False, on_step: Optional[Callable] = None,
                  _idx: Optional[List[int]] = None) -> List[complex]:
    """CLRS RECURSIVE-FFT(a, n); n = len(a) must be a power of 2. invert=True uses omega_n^{-1}
    (the caller divides by n). on_step(event, info) reports "leaf" and "combine" with the original
    coefficient indices of the subproblem, so a trace can draw the recursion tree."""
    n = len(a)
    idx = list(range(n)) if _idx is None else _idx
    if n == 1:                                       # base case: DFT of one coefficient is itself
        if on_step:
            on_step("leaf", {"idx": idx, "y": [a[0]]})
        return [a[0]]
    ang = (-2.0 if invert else 2.0) * math.pi / n
    wn = complex(math.cos(ang), math.sin(ang))       # omega_n = e^{2 pi i / n}
    w = complex(1.0, 0.0)
    a_even = a[0::2]                                 # a0, a2, ..., a_{n-2}
    a_odd = a[1::2]                                  # a1, a3, ..., a_{n-1}
    y0 = recursive_fft(a_even, invert, on_step, idx[0::2])
    y1 = recursive_fft(a_odd, invert, on_step, idx[1::2])
    y = [complex(0.0, 0.0)] * n
    for k in range(n // 2):                          # butterfly operations
        t = w * y1[k]                                # twiddle factor times odd part
        y[k] = y0[k] + t
        y[k + n // 2] = y0[k] - t
        w = w * wn
    if on_step:
        on_step("combine", {"idx": idx, "y": y, "y0": y0, "y1": y1, "n": n})
    return y


def next_pow2(m: int) -> int:
    n = 1
    while n < m:
        n *= 2
    return n


def multiply_polynomials(a: List[int], b: List[int], hook_a: Optional[Callable] = None) -> List[int]:
    """Coefficients of A(x) B(x) (lowest degree first), rounded to integers. Length len(a) + len(b) - 1."""
    if not a or not b:
        return []
    m = len(a) + len(b) - 1
    n = next_pow2(m)
    fa = recursive_fft([complex(v, 0.0) for v in a] + [complex(0.0, 0.0)] * (n - len(a)), False, hook_a)
    fb = recursive_fft([complex(v, 0.0) for v in b] + [complex(0.0, 0.0)] * (n - len(b)))
    prod = [fa[k] * fb[k] for k in range(n)]        # pointwise multiplication
    c = recursive_fft(prod, True)                    # inverse DFT (times n)
    return [int(round(c[k].real / n)) for k in range(m)]


def digits(s: str) -> List[int]:
    """Decimal digits, least significant first."""
    return [int(ch) for ch in reversed(s.strip())]


def carry(coeffs: List[int]) -> str:
    """Evaluate the coefficient polynomial at x = 10 by propagating carries."""
    out, c = [], 0
    for v in coeffs:
        c += v
        out.append(c % 10)
        c //= 10
    while c:
        out.append(c % 10)
        c //= 10
    s = "".join(str(d) for d in reversed(out)).lstrip("0")
    return s or "0"


def multiply(x: str, y: str) -> str:
    return carry(multiply_polynomials(digits(x), digits(y)))


def load(path: Path):
    with open(path, newline="") as f:
        return [(r["a"], r["b"]) for r in csv.DictReader(f)]


def main() -> None:
    pairs = load(Path(__file__).resolve().parents[1] / "data" / "numbers.csv")
    a, b = pairs[0]
    coeffs = multiply_polynomials(digits(a), digits(b))
    print("convolution coefficients (lowest first): " + " ".join(str(v) for v in coeffs))
    for a, b in pairs:
        n = next_pow2(len(a) + len(b) - 1)
        print(f"{a} x {b} = {multiply(a, b)}  (FFT size {n})")


if __name__ == "__main__":
    main()
