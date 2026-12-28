from backend.engine import Session, SCENARIOS
import pytest


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_reproducibility_and_execution_order(scenario):
    a = Session(9, scenario, run_id="same")
    b = Session(9, scenario, run_id="same")
    b.plants = dict(reversed(list(b.plants.items())))
    for _ in range(420):
        assert a.step() == b.step()


def test_isolation_and_maintenance():
    run = Session(70, "hidden_overheating")
    other = Session(70, "normal", charger_id="EV-04")
    assert not run.recover("C")
    rows = [run.step()["policies"] for _ in range(850)]
    decision = next(i for i, row in enumerate(rows) if row["C"]["state"] == "ISOLATED")
    c = rows[decision]["C"]
    assert (
        c["sensor_latched"]
        and c["current_a"] > 0
        and c["event"]["cut_effective_tick"] == c["tick"] + 1
    )
    assert all(r["C"]["current_a"] == 0 for r in rows[decision + 1 :])
    assert (
        rows[-1]["C"]["ground_truth_c"]
        < c["ground_truth_c"]
        < rows[-1]["A"]["ground_truth_c"]
    )
    assert rows[-1]["C"]["decision_snapshot"]["tick"] == c["tick"]
    assert rows[-1]["C"]["recovery_ready"] and run.recover("C")
    assert run.events[-1]["reason"] == "MANUAL_VERIFIED"
    assert run.step()["policies"]["C"]["current_a"] > 0
    assert other.step()["policies"]["C"]["state"] == "NORMAL"


def test_no_true_temperature_leak():
    run = Session(71, "blind_spot")
    final = [run.step() for _ in range(900)][-1]
    for row in final["policies"].values():
        assert row["ground_truth_c"] > 57 and row["state"] == "NORMAL"
        assert row["sensor_c"] < 57


def test_matched_branches_before_intervention():
    run = Session(72, "normal", vary_capacity=True, duration=10)
    for _ in range(10):
        a, b, c = run.step()["policies"].values()
        for key in ["ground_truth_c", "current_a", "sensor_c", "predicted_c"]:
            assert a[key] == b[key] == c[key]
    with pytest.raises(StopIteration):
        run.step()
