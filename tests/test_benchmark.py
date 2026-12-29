"""Paired simulation, CSV parity, and live authenticated replay."""

import csv
import json
from pathlib import Path

import numpy as np
import pytest

from benchmarks.experiment import CONFIG, SCENARIOS, SUITES, run
from benchmarks.metrics import bootstrap, pairs, summaries
from benchmarks import monte_carlo as mc


@pytest.fixture(scope="module")
def data():
    return mc.rows()


@pytest.mark.parametrize("suite", SUITES)
def test_seed_blocks_and_reference(data, suite):
    base, count = SUITES[suite]
    batch = run(suite)
    assert batch == [r for r in data if r["suite"] == suite]
    assert len(batch) == 8 * count * 3
    file = Path("experiments/evidence_lab") / f"{suite}.csv"
    with file.open(encoding="utf-8") as handle:
        for index, (actual, original) in enumerate(zip(batch, csv.DictReader(handle), strict=True)):
            assert actual["scenario"] == SCENARIOS[index // (3 * count)]
            assert actual["seed"] == int(original["seed"]) == base + index // 3
            assert actual["policy"] == original["policy"][0] == "ABC"[index % 3]
            for key in (
                "reference_peak_c",
                "reference_hot_s",
                "hot_s",
                "stop_s",
                "latency_s",
                "healthy",
                "downtime_pct",
                "post_fault_stop",
                "false_stop",
            ):
                field = {"post_fault_stop": "detected", "false_stop": "false_isolation"}.get(
                    key, key
                )
                assert actual[field] == (float(original[key]) if original[key] else None)


def test_metrics_and_denominators(data):
    stress = [r for r in data if r["suite"] == "stress"]
    for r in stress:
        assert (r["latency_s"] is not None) == bool(r["detected"])
        if r["detected"]:
            assert r["latency_s"] == r["stop_s"] - CONFIG["onset_s"] > 0
        if r["scenario"] == "blind_spot":
            assert r["missed"] and r["hot_s"] == r["reference_hot_s"] > 0
    stats = summaries(stress)
    assert [s["false_isolation"] for s in stats] == [0, 22, 6]
    for s in stats:
        assert s["healthy"] == 299
        assert s["eligible"] == 500 == s["detected"] + s["early"] + s["missed"]
    differences, comparisons = pairs(stress)
    assert len(differences) == 2400
    assert comparisons[-1]["false_first_only"] == 16
    assert comparisons[-1]["second_only"] == 2
    with pytest.raises(ValueError):
        pairs(stress[1:])


def test_reproducibility_and_frozen_config():
    assert run("development", k=1) == run("development", k=1)
    with pytest.raises(ValueError):
        run("stress", residual_c=8)
    assert bootstrap(np.full((8, 100), 2.0)) == [2.0, 2.0]
    manifest = json.loads((mc.ensure_results() / "manifest.json").read_text(encoding="utf-8"))
    assert mc.digest(CONFIG) == manifest["config_hash"]
    for name, expected in manifest["file_sha256"].items():
        import hashlib

        content = (mc.RESULTS / name).read_text(encoding="utf-8").encode()
        assert hashlib.sha256(content).hexdigest() == expected


@pytest.mark.parametrize("seed", [1000, 1010, 1020, 1030, 1040, 1050, 1060, 1070, 2300, 2500, 2700])
def test_live_engine_matches_batch(data, seed):
    outcome = mc.replay(seed)
    assert len(outcome["history"]) == 900
    for record in (r for r in data if r["seed"] == seed):
        samples = [frame["policies"][record["policy"]] for frame in outcome["history"]]
        assert sum(r["ground_truth_c"] >= 57 for r in samples) == record["hot_s"]
        assert round(max(r["ground_truth_c"] for r in samples), 3) == record["peak_c"]
        stop = next((r for r in samples if r["state"] == "ISOLATED"), {})
        assert stop.get("tick") == record["stop_s"]
        if stop:
            assert stop["auth_ok"]
            assert stop["reason"] == record["reason"]
            for field in ("sensor_c", "predicted_c", "lower_bound_c", "upper_bound_c", "streak"):
                assert stop[field] == pytest.approx(record[field])


def test_replay_invalid_seed_and_source_change(monkeypatch):
    with pytest.raises(ValueError):
        mc.replay(999)
    monkeypatch.setattr(mc, "engine_hash", lambda: "changed")
    assert mc.replay(1000)["changed"]
