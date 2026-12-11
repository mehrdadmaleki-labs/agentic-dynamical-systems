"""Exact scalar linear dynamics: dx/dt = a*x."""
from dataclasses import dataclass
from math import exp, isfinite


@dataclass(frozen=True)
class LinearSystem:
    a: float

    def __post_init__(self):
        if not isfinite(self.a):
            raise ValueError("a must be finite")

    def derivative(self, x: float) -> float:
        return self.a * x

    def evolve(self, x0: float, t: float) -> float:
        if not isfinite(x0) or not isfinite(t) or t < 0:
            raise ValueError("Require finite x0 and finite nonnegative t")
        return x0 * exp(self.a * t)

    def trajectory(self, x0: float, dt: float, steps: int) -> list[tuple[float, float]]:
        if not isfinite(dt) or dt <= 0 or not isinstance(steps, int) or steps < 0:
            raise ValueError("Require positive finite dt and nonnegative integer steps")
        return [(i * dt, self.evolve(x0, i * dt)) for i in range(steps + 1)]
