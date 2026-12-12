"""Scalar numerical integration for dx/dt = f(t, x)."""
from collections.abc import Callable
from math import isfinite

RHS = Callable[[float, float], float]
Stepper = Callable[[RHS, float, float, float], float]


def euler(f: RHS, t: float, x: float, h: float) -> float:
    return x + h * f(t, x)


def rk4(f: RHS, t: float, x: float, h: float) -> float:
    k1 = f(t, x)
    k2 = f(t + h / 2, x + h * k1 / 2)
    k3 = f(t + h / 2, x + h * k2 / 2)
    k4 = f(t + h, x + h * k3)
    return x + h * (k1 + 2*k2 + 2*k3 + k4) / 6


def integrate(f: RHS, x0: float, h: float, steps: int,
              stepper: Stepper, t0: float = 0.0) -> list[tuple[float, float]]:
    if not all(map(isfinite, (x0, h, t0))) or h <= 0:
        raise ValueError('Require finite initial values and positive finite step size')
    if type(steps) is not int or steps < 0:
        raise ValueError('steps must be a nonnegative integer')
    x = x0
    result = [(t0, x)]
    for i in range(steps):
        t = t0 + i*h
        x = stepper(f, t, x, h)
        if not isfinite(x):
            raise ArithmeticError('Non-finite numerical state')
        result.append((t0 + (i+1)*h, x))
    return result
