"""Gradient descent (CLRS 4th ed., Section 33.3) applied to a real problem:
fitting a credit-risk line, default rate versus credit-card utilisation, by minimising the mean squared error.

Model: default_rate ~ b + w * x with x = (utilisation - mean utilisation) / 10, i.e. w is the rise in the default
rate per 10 percentage points of utilisation and b is the default rate at the average utilisation. Centring the
feature makes the problem well conditioned, so a fixed step size converges quickly.

f(w, b) = (1/m) sum_i (b + w x_i - y_i)^2 is convex and smooth, with gradient
    df/dw = (2/m) sum_i (b + w x_i - y_i) x_i,     df/db = (2/m) sum_i (b + w x_i - y_i).

GRADIENT-DESCENT(f, x(0), gamma, T) as in CLRS: for t = 0..T-1 add x(t) to a running sum and step
x(t+1) = x(t) - gamma * grad f(x(t)); return the average of x(0..T-1). CLRS analyses the average iterate; for a
smooth, strongly convex f like this one the last iterate x(T) converges too (geometrically), so both are reported.
The closed-form least-squares solution is the reference answer.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple


@dataclass
class Data:
    names: List[str]
    util: List[float]
    y: List[float]
    xbar: float
    x: List[float]          # centred, scaled feature


def loss(p: Tuple[float, float], x: List[float], y: List[float]) -> float:
    w, b = p
    s = 0.0
    for xi, yi in zip(x, y):
        r = b + w * xi - yi
        s += r * r
    return s / len(x)


def gradient(p: Tuple[float, float], x: List[float], y: List[float]) -> Tuple[float, float]:
    w, b = p
    gw = 0.0
    gb = 0.0
    for xi, yi in zip(x, y):
        r = b + w * xi - yi
        gw += r * xi
        gb += r
    m = len(x)
    return 2.0 * gw / m, 2.0 * gb / m


def gradient_descent(grad: Callable, x0: Tuple[float, float], gamma: float, T: int,
                     on_step: Optional[Callable] = None) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """CLRS GRADIENT-DESCENT. Returns (average of x(0..T-1), last iterate x(T)).
    on_step(t, point, gradient) is called for t = 0..T-1 before each step."""
    if T < 1:
        raise ValueError("T must be at least 1")
    sw = 0.0
    sb = 0.0
    w, b = x0
    for t in range(T):
        sw += w                                      # sum = sum + x(t)
        sb += b
        gw, gb = grad((w, b))
        if on_step:
            on_step(t, (w, b), (gw, gb))
        w = w - gamma * gw                           # x(t+1) = x(t) - gamma * grad f(x(t))
        b = b - gamma * gb
    return (sw / T, sb / T), (w, b)


def closed_form(x: List[float], y: List[float]) -> Tuple[float, float]:
    """Least-squares line: w = Sxy / Sxx, b = ybar - w xbar (here xbar = 0 after centring)."""
    m = len(x)
    xm = sum(x) / m
    ym = sum(y) / m
    sxy = sum((a - xm) * (c - ym) for a, c in zip(x, y))
    sxx = sum((a - xm) * (a - xm) for a in x)
    w = sxy / sxx
    return w, ym - w * xm


def load(path: Path) -> Data:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    util = [float(r["utilisation_pct"]) for r in rows]
    xbar = sum(util) / len(util)
    return Data([r["segment"] for r in rows], util, [float(r["default_rate_pct"]) for r in rows], xbar,
                [(u - xbar) / 10.0 for u in util])


GAMMA = 0.05
T = 80


def main() -> None:
    d = load(Path(__file__).resolve().parents[1] / "data" / "utilisation_defaults.csv")
    losses = {}

    def rec(t, p, g):
        if t in (0, 1, 5, 10, 20, 40, T - 1):
            losses[t] = loss(p, d.x, d.y)
    avg, last = gradient_descent(lambda p: gradient(p, d.x, d.y), (0.0, 0.0), GAMMA, T, rec)
    cw, cb = closed_form(d.x, d.y)
    print(f"gamma {GAMMA}, T {T}, mean utilisation {d.xbar:.1f}%")
    print("loss at t: " + "  ".join(f"{t}:{v:.6f}" for t, v in losses.items()))
    print(f"last iterate: w {last[0]:.6f}  b {last[1]:.6f}  loss {loss(last, d.x, d.y):.6f}")
    print(f"average iterate (CLRS output): w {avg[0]:.6f}  b {avg[1]:.6f}  loss {loss(avg, d.x, d.y):.6f}")
    print(f"closed form: w {cw:.6f}  b {cb:.6f}  loss {loss((cw, cb), d.x, d.y):.6f}")
    print(f"model: default rate = {last[1]:.4f} + {last[0]:.4f} x (utilisation - {d.xbar:.0f}) / 10")


if __name__ == "__main__":
    main()
