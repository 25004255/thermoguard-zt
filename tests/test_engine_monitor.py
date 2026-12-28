import pytest
from pydantic import ValidationError
from backend.models import Telemetry
from backend.monitor import Authenticator, Monitor, Controller


def sample(t=1, sensor=30.0, **changes):
    fields = dict(
        run_id="run",
        charger_id="EV-01",
        policy="B",
        tick=t,
        time_s=float(t),
        current_a=0.0,
        ambient_c=30.0,
        sensor_c=sensor,
    )
    return Telemetry(**(fields | changes))


@pytest.fixture
def gateway():
    return Authenticator("run", ["EV-01", "EV-02"])


@pytest.fixture
def monitor():
    return Monitor("run", "EV-01", "B", 30.0)


@pytest.mark.parametrize(
    "fields",
    [
        {"sensor_c": float("nan")},
        {"time_s": float("inf")},
        {"scenario": "normal"},
        {"ground_truth_c": 30.0},
        {"current_a": "8"},
    ],
)
def test_detector_input_boundary(fields):
    with pytest.raises(ValidationError):
        sample(**fields)


def test_ordering_and_authorization(gateway):
    accept = gateway.accept
    first = gateway.sign(sample())
    assert accept(first, "EV-01", "B", 1)
    assert accept(first, "EV-01", "B", 1) is None
    assert accept(first, "EV-01", "B", 2) is None
    assert accept(first, "EV-02", "B", 1) is None
    assert accept(first, "EV-03", "B", 1) is None
    assert accept(gateway.sign(sample(2, run_id="other")), "EV-01", "B", 2) is None
    assert accept(gateway.sign(sample(policy="A")), "EV-01", "A", 1)
    assert accept(gateway.sign(sample(charger_id="EV-02")), "EV-02", "B", 1)
    assert gateway.last_tick[("run", "B", "EV-01")] == 1


def test_original_bytes_and_timeout(gateway, monitor):
    controller = Controller()
    for t in range(1, 9):
        signed = gateway.sign(sample(t, current_a=10.0))
        broken = signed.model_copy(update={"payload": signed.payload + b" "})
        report = monitor.observe(gateway, t, broken)
        assert not report.auth_ok and report.status == "INVALID_DATA"
        assert monitor.estimate == 30 and gateway.last_tick == {}
        controller.update(report)
    assert controller.state == "ISOLATED" and report.reason == "TIMEOUT"
    fresh = monitor.observe(gateway, 9, gateway.sign(sample(9, 32.0)))
    assert (
        fresh.status == "RESYNC"
        and fresh.residual_c is None
        and monitor.estimate == 32.0
    )


def test_null_sensor(gateway, monitor):
    r = monitor.observe(gateway, 1, gateway.sign(sample(1, None, current_a=8.0)))
    assert r.auth_ok and r.status == "MISSING_SENSOR"
    assert r.predicted_c > 30 and r.residual_c is None and r.streak == 0
    assert monitor.observe(gateway, 2, None).status == "INVALID_DATA"


@pytest.mark.parametrize(
    "temp,reason", [(23.0, "SENSOR_SUSPECT"), (37.0, "UNEXPECTED_HEATING")]
)
def test_persistence(gateway, monitor, temp, reason):
    c = Controller()
    for t in range(1, 6):
        r = monitor.observe(gateway, t, gateway.sign(sample(t, temp)))
        c.update(r)
        assert r.streak == t
        if t < 5:
            assert not r.thermal_alert and c.state == "WARNING"
    assert r.thermal_alert and r.reason == reason and c.state == "ISOLATED"
    assert c.confirm_maintenance() is None
    for t in range(6, 11):
        c.update(monitor.observe(gateway, t, gateway.sign(sample(t))))
    assert c.state == "RECOVERY" and c.stopped and c.sensor_latched == (temp < 30)
    c.update(monitor.observe(gateway, 11, gateway.sign(sample(11, None))))
    assert c.state == "ISOLATED" and c.confirm_maintenance() is None


def test_reversal_boundaries_and_missing(gateway, monitor):
    for t, (temp, streak) in enumerate(
        [(24.0, 0), (36.0, 0), (23.0, 1), (22.0, 2), (37.0, 1), (None, 0), (38.0, 1)], 1
    ):
        assert (
            monitor.observe(gateway, t, gateway.sign(sample(t, temp))).streak == streak
        )


def test_direct_threshold(gateway, monitor):
    r = monitor.observe(gateway, 1, gateway.sign(sample(sensor=57.0)))
    assert r.status == "OVERHEAT" and r.thermal_alert
