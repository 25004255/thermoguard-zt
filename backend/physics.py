"""Illustrative thermal parameters only. Temperatures in °C, time in seconds."""

from dataclasses import dataclass
from math import exp, isfinite, sqrt
from .models import Model


def check_step(dt: float, tau: float) -> None:
    if not (0 < dt <= tau and isfinite(tau)):
        raise ValueError("Expected 0 < step <= fastest time constant")


def euler(t: float, current: float, ambient: float, dt: float, model: Model) -> float:
    check_step(dt, model.capacity_j_k / model.conductance_w_k)
    power = current**2 * model.resistance_ohm - model.conductance_w_k * (t - ambient)
    return t + dt * power / model.capacity_j_k


def analytical(
    t: float, current: float, ambient: float, elapsed: float, model: Model
) -> float:
    equilibrium = ambient + current**2 * model.resistance_ohm / model.conductance_w_k
    return equilibrium + (t - equilibrium) * exp(
        -elapsed * model.conductance_w_k / model.capacity_j_k
    )


@dataclass
class ThermalEnvelope:
    """Nominal enclosure only: R ∈ [.09,.11], G ∈ [.32,.52], C ∈ [39,60].

    For dt <= min(C/G) the Euler map is nondecreasing in the previous
    temperature. Optimize G at each endpoint (including below ambient),
    then choose capacity according to the sign of the net power.
    Measurement allowance is applied to outputs only, never fed back.
    """

    low: float
    high: float

    def __post_init__(self):
        if not isfinite(self.low) or not isfinite(self.high) or self.low > self.high:
            raise ValueError("Invalid initial temperature interval")

    def advance(self, current: float, ambient: float, dt: float) -> None:
        check_step(dt, 39 / 0.52)
        left, right = self.low - ambient, self.high - ambient
        qlo = current**2 * 0.09 - (0.52 if left >= 0 else 0.32) * left
        qhi = current**2 * 0.11 - (0.32 if right >= 0 else 0.52) * right
        self.low += dt * qlo / (60 if qlo >= 0 else 39)
        self.high += dt * qhi / (39 if qhi >= 0 else 60)


def fastest_tau(c1: float, c2: float, g2a: float, g12: float = 1.2) -> float:
    """Reciprocal of larger eigenvalue of the coupled heat-loss operator."""
    if not all(isfinite(x) and x > 0 for x in (c1, c2, g2a, g12)):
        raise ValueError("Capacities and conductances must be positive and finite")
    a, b, c = g12 / c1, g12 / c2, g2a / c2
    return 2 / (a + b + c + sqrt((a + b + c) ** 2 - 4 * a * c))


@dataclass
class Plant:
    """Two independent physical nodes and a first-order sensor with 4 s lag."""

    connector: float
    housing: float
    sensor: float
    c1: float = 18.0
    c2: float = 48.0

    def advance(
        self, current: float, ambient: float, r: float, g: float, dt: float = 1.0
    ) -> None:
        check_step(dt, min(4.0, fastest_tau(self.c1, self.c2, g)))
        if not (isfinite(r) and r > 0):
            raise ValueError("Invalid contact resistance")
        q = 1.2 * (self.connector - self.housing)
        self.connector += dt * (current**2 * r - q) / self.c1
        self.housing += dt * (q - g * (self.housing - ambient)) / self.c2
        self.sensor += dt * (self.connector - self.sensor) / 4
