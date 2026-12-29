"""One local classroom lab, shared by all tabs. Run one Uvicorn worker."""

import asyncio
import csv
import io
import logging
import os
import sys
import time
from collections import deque
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Literal
from uuid import uuid4
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.gzip import GZipMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from pydantic import Field
from .engine import Session, SCENARIOS
from .models import Contract, Scenario, Policy
from .storage import Audit

ROOT = Path(__file__).resolve().parents[1]
CHARGERS = ["EV-01", "EV-02", "EV-03", "EV-04"]
SPEEDS = [1, 2, 5, 10, 20, 30, 60, 120]
logger = logging.getLogger("uvicorn.error")


class Command(Contract):
    scenario: Scenario | None = None
    seed: int | None = Field(None, ge=0, le=2147483643)
    speed: Literal[1, 2, 5, 10, 20, 30, 60, 120] | None = None
    policy: Policy | None = None
    charger_id: Literal["EV-01", "EV-02", "EV-03", "EV-04"] = "EV-03"


class Lab:
    def __init__(self, path):
        self.audit = Audit(path)
        self.reset(42, "normal", 1, False)
        for _ in range(99):
            self.advance()

    def reset(self, seed, scenario, speed, demo):
        self.run_id = uuid4().hex
        self.seed, self.scenario, self.speed, self.demo = seed, scenario, speed, demo
        self.running = False
        self.sessions = {
            c: Session(
                seed if c == "EV-03" else seed + i + 1,
                scenario if c == "EV-03" else "normal",
                run_id=self.run_id,
                charger_id=c,
            )
            for i, c in enumerate(CHARGERS)
        }
        self.sessions["EV-04"].demand.fill(0.0)
        self.history = deque(maxlen=900)
        self.events = deque(maxlen=100)
        self.advance()

    def record(self, events):
        self.audit.save(events)
        self.events.extend(events)

    def advance(self):
        points = {c: s.step()["policies"] for c, s in self.sessions.items()}
        tick = self.sessions["EV-03"].tick
        self.history.append(dict(tick=tick, time_s=tick, policies=points["EV-03"], points=points))
        self.record([r["event"] for group in points.values() for r in group.values() if r["event"]])
        if tick >= 900:
            self.running = False

    def play(self):
        if not self.running and len(self.history) < 900:
            self.running = True
            self.anchor = time.monotonic()

    async def clock(self):
        while True:
            await asyncio.sleep(0.025)
            if self.running:
                steps = min(12, int((time.monotonic() - self.anchor) * self.speed))
                try:
                    for _ in range(steps):
                        self.advance()
                        self.anchor += 1 / self.speed
                        if not self.running:
                            break
                except Exception:
                    self.running = False
                    logger.exception("Simulation paused")

    def state(self, since=0):
        history = list(self.history)
        if 0 < since <= len(history):
            history = history[since:] or history[-1:]
        return dict(
            run_id=self.run_id,
            scenarios=SCENARIOS,
            scenario=self.scenario,
            seed=self.seed,
            running=self.running,
            speed=self.speed,
            history=history,
            events=list(self.events),
            demo=self.demo,
        )


@asynccontextmanager
async def lifespan(app):
    global lab, job, launch_lock
    lab = Lab(os.environ.get("TG_DB", str(ROOT / "audit.sqlite3")))
    job = None
    launch_lock = asyncio.Lock()
    task = asyncio.create_task(lab.clock())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        if job and job.returncode is None:
            job.terminate()
            await job.wait()


app = FastAPI(title="ThermoGuard-ZT", version="4.0.0", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
app.add_middleware(GZipMiddleware, minimum_size=2048, compresslevel=1)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": app.version}


@app.get("/api/state")
async def state(since: int = Query(0, ge=0), run_id: str | None = None):
    return JSONResponse(lab.state(0 if run_id and run_id != lab.run_id else since))


@app.get("/api/settings")
async def settings():
    return {"speeds": SPEEDS, "config": lab.sessions["EV-03"].config.model_dump()}


@app.get("/api/scenarios")
async def scenarios():
    return SCENARIOS


@app.get("/api/chargers")
async def chargers():
    return lab.history[-1]["points"]


@app.get("/api/demo/truth")
async def truth():
    return {
        c: {p: r["ground_truth_c"] for p, r in g.items()}
        for c, g in lab.history[-1]["points"].items()
    }


@app.get("/api/events")
async def events(
    run_id: str | None = None, limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)
):
    return lab.audit.page(run_id or lab.run_id, limit, offset)


@app.get("/api/export.json")
async def export_json():
    return JSONResponse(lab.state())


@app.get("/api/export.csv")
async def export_csv():
    output = io.StringIO()
    fields = [
        k for k in lab.history[-1]["policies"]["A"] if k not in ("event", "decision_snapshot")
    ]
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for f in lab.history:
        for g in f["points"].values():
            writer.writerows(g.values())
    return Response(
        output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=telemetry.csv"},
    )


@app.post("/api/demo/start")
@app.post("/api/demo")
async def demo(cmd: Command = Command()):
    lab.reset(42, "hidden_overheating", cmd.speed or 10, True)
    lab.play()
    return JSONResponse(lab.state())


@app.post("/api/scenario")
@app.post("/api/reset")
async def reset(cmd: Command = Command()):
    lab.reset(
        lab.seed if cmd.seed is None else cmd.seed,
        cmd.scenario or lab.scenario,
        cmd.speed or lab.speed,
        False,
    )
    return JSONResponse(lab.state())


@app.post("/api/start")
@app.post("/api/resume")
async def start(cmd: Command = Command()):
    if (cmd.scenario and cmd.scenario != lab.scenario) or (
        cmd.seed is not None and cmd.seed != lab.seed
    ):
        await reset(cmd)
    if cmd.speed:
        lab.speed = cmd.speed
    lab.play()
    return JSONResponse(lab.state())


@app.post("/api/pause")
async def pause():
    lab.running = False
    return JSONResponse(lab.state())


@app.post("/api/speed")
async def speed(cmd: Command):
    if cmd.speed is None:
        raise HTTPException(422, "SPEED_REQUIRED")
    lab.speed = cmd.speed
    lab.anchor = time.monotonic()
    return JSONResponse(lab.state())


@app.post("/api/recovery")
@app.post("/api/recover")
async def recovery(cmd: Command):
    if cmd.policy is None:
        raise HTTPException(422, "POLICY_REQUIRED")
    session = lab.sessions[cmd.charger_id]
    if not session.recover(cmd.policy):
        raise HTTPException(409, "RECOVERY_LOCKED")
    event = session.events[-1]
    lab.record([event])
    row = lab.history[-1]["points"][cmd.charger_id][cmd.policy]
    row.update(
        state=event["state"],
        reason=event["reason"],
        sensor_latched=event["sensor_latched"],
        recovery_ready=False,
    )
    return JSONResponse(lab.state())


@app.get("/api/benchmark")
async def benchmark():
    return {
        "status": "idle"
        if job is None
        else "running"
        if job.returncode is None
        else "complete"
        if job.returncode == 0
        else "failed"
    }


@app.post("/api/benchmark/run", status_code=202)
async def launch():
    global job
    async with launch_lock:
        if job and job.returncode is None:
            raise HTTPException(409, "BUSY")
        job = await asyncio.create_subprocess_exec(
            sys.executable, "-m", "benchmarks.monte_carlo", cwd=ROOT
        )
    return await benchmark()


@app.get("/api/research")
def research():
    return download("summary.json")


@app.get("/api/experiments")
@app.get("/api/research/rows")
def experiments():
    from benchmarks.monte_carlo import rows

    return rows()


@app.get("/api/experiments/{seed}")
@app.get("/api/research/replay")
def replay_seed(seed: int):
    from benchmarks.monte_carlo import replay

    try:
        return JSONResponse(replay(seed))
    except ValueError:
        raise HTTPException(404, "UNKNOWN_SEED") from None


@app.post("/api/experiments/replay")
def replay_command(cmd: Command):
    if cmd.seed is None:
        raise HTTPException(422, "SEED_REQUIRED")
    return replay_seed(cmd.seed)


@app.get("/api/research/{name}")
def download(name: str):
    from benchmarks.monte_carlo import ensure_results

    if name not in {
        "summary.json",
        "raw_results.csv",
        "paired_results.csv",
        "config.json",
        "report.md",
        "manifest.json",
    }:
        raise HTTPException(404, "UNKNOWN_REPORT")
    return FileResponse(ensure_results() / name)


@app.get("/", include_in_schema=False)
async def community():
    return FileResponse(ROOT / "web" / "community.html")


@app.post("/api/guided")
async def guided():
    lab.reset(42, "hidden_overheating", 2, True)
    for _ in range(300):
        lab.advance()
    lab.play()
    return JSONResponse(lab.state())


app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")
