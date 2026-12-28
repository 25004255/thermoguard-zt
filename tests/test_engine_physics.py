from itertools import product
from random import Random
import pytest
from pydantic import ValidationError

from backend.models import Model
from backend.physics import (
    Plant,
    ThermalEnvelope,
    analytical,
    check_step,
    euler,
    fastest_tau,
)


def test_equilibrium_and_cooling():
    m = Model()
    assert euler(46, 8, 30, 1, m) == 46
    assert 30 < euler(46, 0, 30, 1, m) < 46
    assert euler(46, 0, 30, 120, m) == 30


def test_convergence():
    m = Model()
    reference = analytical(30, 10, 30, 120, m)

    def error(n):
        value = 30
        for _ in range(n):
            value = euler(value, 10, 30, 120 / n, m)
        return abs(value - reference)

    assert error(480) < error(240) < error(120) < 0.05


@pytest.mark.parametrize("dt", [0, -1, float("nan"), float("inf"), 120.001])
def test_step_limits(dt):
    with pytest.raises(ValueError):
        euler(30, 8, 30, dt, Model())


@pytest.mark.parametrize("x", [0, -1, float("inf"), float("nan"), "2.3"])
def test_invalid_parameters(x):
    with pytest.raises(ValidationError):
        Model(capacity_j_k=x)


def test_coupled_plant():
    p = Plant(40.0, 30.0, 29.0)
    p.advance(8.0, 25.0, 0.1, 0.6)
    assert p.connector == pytest.approx(40 + (6.4 - 12) / 18)
    assert p.housing == pytest.approx(30 + (12 - 3) / 48)
    assert p.sensor == pytest.approx(29 + (p.connector - 29) / 4)
    assert fastest_tau(18, 48, 0.6 * 1.38) > 10
    with pytest.raises(ValueError):
        check_step(12, fastest_tau(18, 48, 0.6 * 1.38))
    with pytest.raises(ValueError):
        fastest_tau(0, 48, 0.6)


def test_interval_enclosure_under_changing_ambient():
    rng = Random(125)
    corners = list(product([0.09, 0.11], [39.0, 60.0], [0.32, 0.52]))
    interior = [
        (rng.uniform(0.09, 0.11), rng.uniform(39, 60), rng.uniform(0.32, 0.52))
        for _ in range(32)
    ]
    for r, c, g in corners + interior:
        m = Model(resistance_ohm=r, capacity_j_k=c, conductance_w_k=g)
        band = ThermalEnvelope(24.0, 24.0)
        t = 24.0
        for step in range(180):
            i = 0 if step % 30 < 15 else rng.uniform(2, 11)
            ambient = 38 if step % 60 < 30 else 12
            t = euler(t, i, ambient, 1.0, m)
            band.advance(i, ambient, 1.0)
            assert band.low - 1e-10 <= t <= band.high + 1e-10
