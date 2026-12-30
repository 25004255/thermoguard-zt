"""Black-box API contracts and deterministic clock advances."""

from concurrent.futures import ThreadPoolExecutor
import time
import pytest
from fastapi.testclient import TestClient
from backend import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TG_DB", str(tmp_path / "test.db"))
    with TestClient(main.app) as c:
        yield c


def test_api(client):
    assert client.get("/api/health").json()["status"] == "ok"
    assert len(client.get("/api/scenarios").json()) == 8
    assert list(client.get("/api/chargers").json()) == main.CHARGERS
    assert client.post("/api/reset", json={"seed": "42"}).status_code == 422
    assert client.post("/api/scenario", json={"scenario": "other"}).status_code == 422
    assert client.post("/api/speed", json={"speed": 0}).status_code == 422
    assert client.post("/api/recover", json={"policy": "B"}).status_code == 409
    assert client.get("/api/events?limit=201").status_code == 422
    assert client.get("/api/benchmark").json()["status"] == "idle"


def test_lifecycle(client):
    initial = client.post("/api/demo", json={"speed": 30}).json()
    with ThreadPoolExecutor(3) as pool:
        runs = list(pool.map(lambda _: client.post("/api/start").json()["run_id"], range(3)))
    assert set(runs) == {initial["run_id"]}
    time.sleep(0.18)
    paused = client.post("/api/pause").json()
    tick = paused["history"][-1]["tick"]
    assert tick > 1
    assert len(client.get("/api/state?since=1").json()["history"]) == tick - 1
    assert len(client.get("/api/export.csv").text.splitlines()) == 1 + tick * 12
    assert client.get("/api/export.json").json() == paused
    new = client.post("/api/reset", json={"scenario": "normal", "seed": 0}).json()
    assert new["seed"] == 0 and not new["running"] and len(new["history"]) == 1
    assert new["run_id"] != paused["run_id"]
    assert client.post("/api/resume").json()["running"]


def test_audit_and_repair(client):
    lab = main.lab
    run = client.post("/api/scenario", json={"scenario": "hidden_overheating"}).json()["run_id"]
    while not lab.history[-1]["policies"]["C"]["recovery_ready"] and len(lab.history) < 900:
        lab.advance()
    assert client.post("/api/recovery", json={"policy": "C"}).status_code == 200
    assert client.post("/api/recovery", json={"policy": "C"}).status_code == 409
    saved = client.get("/api/events").json()
    assert saved[0]["reason"] == "MANUAL_VERIFIED"
    assert any(e["state"] == "ISOLATED" for e in saved)
    assert all(e["charger_id"] == "EV-03" for e in saved)
    lab.audit.save(saved)
    client.post("/api/reset")
    assert client.get("/api/events").json() == []
    assert client.get("/api/events", params={"run_id": run}).json() == saved


def test_research(client):
    assert client.get("/api/research").json()["hash"]
    assert client.get("/api/research/other.txt").status_code == 404
    assert client.get("/api/research/replay?seed=0").status_code == 404
    data = client.post("/api/experiments/replay", json={"seed": 1000}).json()
    assert len(data["history"]) == 900 and data["seed"] == 1000
    assert client.get("/api/research/rows").json()[0]["policy"] == "A"


def test_guided_community(client):
    assert "community.js" in client.get("/").text
    assert "app.js" in client.get("/index.html").text
    demo = client.post("/api/guided").json()
    client.post("/api/pause")
    first = demo["history"][-1]["points"]
    assert first["EV-04"]["C"]["current_a"] == 0
    assert first["EV-03"]["C"]["current_a"] > 0
    assert demo["demo"] and demo["seed"] == 42
    for _ in range(70):
        main.lab.advance()
    rows = [f["policies"]["C"] for f in main.lab.history]
    alarm = next(r for r in rows if r["state"] == "ISOLATED")
    assert alarm["reason"] == "SENSOR_SUSPECT"
    assert rows[alarm["tick"]]["current_a"] == 0
    assert rows[-1]["recovery_ready"]


def test_background_lock(client, monkeypatch):
    import asyncio
    from types import SimpleNamespace

    job = SimpleNamespace(returncode=None)

    async def simulated_launch(*args, **kwargs):
        await asyncio.sleep(0.03)
        return job

    monkeypatch.setattr(main.asyncio, "create_subprocess_exec", simulated_launch)
    try:
        with ThreadPoolExecutor(2) as pool:
            codes = list(
                pool.map(lambda _: client.post("/api/benchmark/run").status_code, range(2))
            )
        assert sorted(codes) == [202, 409]
        assert client.get("/api/health").status_code == 200
    finally:
        job.returncode = 0
