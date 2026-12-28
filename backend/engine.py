"""One connector and three independent branches. One tick equals one second."""

from typing import get_args
from uuid import uuid4
import numpy as np
from .models import DemoTruth, Model, Policy, RunConfig, Scenario, Telemetry, Thresholds
from .monitor import Authenticator, Controller, Monitor
from .physics import Plant, fastest_tau, check_step

SCENARIOS = list(get_args(Scenario))
ONSET = 300


class Session:
    """Pre-generate shared inputs in the same draw order as the Evidence Lab.

    The optional capacity variation is a separate experiment. It uses a second
    stream so enabling it never changes the requested load or observations'
    additive noise. The standard runs use the unmodified lab capacities.
    """

    def __init__(
        self,
        seed: int,
        scenario: Scenario,
        *,
        run_id: str | None = None,
        charger_id: str = "EV-03",
        stress: bool = False,
        duration: int = 900,
        vary_capacity: bool = False,
        thresholds: Thresholds = Thresholds(),
        model: Model = Model(),
    ):
        self.run_id = run_id or uuid4().hex
        self.config = RunConfig(
            run_id=self.run_id,
            seed=seed,
            scenario=scenario,
            simulation_duration=duration,
            evaluation_id=("stress" if stress else "core")
            + ("_variable" if vary_capacity else ""),
            thresholds=thresholds,
            model=model,
        )
        self.charger_id = charger_id
        self.tick = 0
        self.events: list[dict] = []
        self.auth = Authenticator(self.run_id, [charger_id])
        rng = np.random.default_rng(seed)
        self.ambient = rng.uniform(26, 32)
        self.r0 = rng.uniform(0.083, 0.117) if stress else rng.uniform(0.093, 0.107)
        self.cooling = rng.uniform(0.62, 1.38) if stress else rng.uniform(0.86, 1.14)
        load = rng.uniform(7.4, 8.4)
        self.noise = rng.normal(0, 0.42 if stress else 0.18, duration)
        self.demand = np.full(duration, load)
        if scenario == "load_change":
            self.demand[:ONSET] = 2.0
        if scenario in ("sensor_stuck", "hidden_overheating"):
            self.demand[:ONSET] = 0.0
        if scenario == "blind_spot":
            self.demand[:] = 6.0
        c1, c2 = 18.0, 48.0
        if vary_capacity:
            variation = np.random.default_rng([seed, 1])
            c1 *= variation.uniform(0.97, 1.03)
            c2 *= variation.uniform(0.97, 1.03)
        # Worst-case lower capacities and greatest ventilation bound the full range.
        check_step(1.0, fastest_tau(18 * 0.97, 48 * 0.97, 0.60 * 1.38))
        self.plants = {
            p: Plant(self.ambient, self.ambient, self.ambient, c1, c2) for p in "ABC"
        }
        self.monitors = {
            p: Monitor(self.run_id, charger_id, p, self.ambient, thresholds, model)
            for p in "ABC"
        }
        self.controllers = {p: Controller(thresholds) for p in "ABC"}
        self.repaired: set[str] = set()

    def step(self) -> dict:
        if self.tick >= self.config.simulation_duration:
            raise StopIteration("Simulation complete")
        index = self.tick
        self.tick += 1
        rows = {p: self._sample(p, index) for p in self.plants}
        return {"tick": self.tick, "time_s": self.tick, "policies": rows}

    def _sample(self, p: Policy, index: int) -> dict:
        scenario = self.config.scenario
        fault = index >= ONSET and p not in self.repaired
        plant, controller = self.plants[p], self.controllers[p]
        requested = float(self.demand[index])
        current = 0.0 if controller.stopped else requested
        r = (
            0.48
            if fault and scenario in ("overheating", "hidden_overheating", "blind_spot")
            else self.r0
        )
        dip = fault and scenario == "ventilation_change" and index < ONSET + 60
        plant.advance(
            current, self.ambient, r, 0.6 * self.cooling * (0.5 if dip else 1.0)
        )
        measured = plant.sensor + float(self.noise[index])
        if fault:
            if scenario in ("sensor_stuck", "hidden_overheating"):
                measured = self.ambient
            elif scenario == "blind_spot":
                measured = self.ambient + 9.0
            elif scenario == "missing_sensor":
                measured = None
        stream = dict(
            run_id=self.run_id, policy=p, charger_id=self.charger_id, tick=self.tick
        )
        telemetry = Telemetry(
            **stream,
            time_s=float(self.tick),
            current_a=current,
            ambient_c=self.ambient,
            sensor_c=measured,
        )
        sample = self.monitors[p].observe(
            self.auth, self.tick, self.auth.sign(telemetry)
        )
        transition = controller.update(sample)
        event = transition.model_dump() if transition else None
        if event:
            self.events.append(event)
        truth = DemoTruth(**stream, ground_truth_c=plant.connector)
        return dict(
            **sample.model_dump(),
            ground_truth_c=truth.ground_truth_c,
            requested_a=requested,
            state=controller.state,
            sensor_latched=controller.sensor_latched,
            event=event,
            recovery_ready=controller.state == "RECOVERY",
            decision_snapshot=controller.decision.model_dump()
            if controller.decision
            else None,
        )

    def recover(self, policy: Policy) -> bool:
        """Explicit operator confirmation of simulated repair after observed cooling."""
        event = self.controllers[policy].confirm_maintenance()
        if event is None:
            return False
        self.events.append(event.model_dump())
        self.repaired.add(policy)
        return True
